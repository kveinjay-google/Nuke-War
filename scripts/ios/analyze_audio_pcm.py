#!/usr/bin/env python3
"""Measure stereo S16LE input PCM; seam metrics do not prove speaker audibility."""
import argparse,array,heapq,json,sys
from pathlib import Path

def analyze(path, rate, block_frames, prefix_frames):
    raw=path.read_bytes()
    if not raw or len(raw)%4:
        raise ValueError('Expected nonempty complete stereo S16LE frames')
    samples=array.array('h',raw)
    if sys.byteorder!='little': samples.byteswap()
    n=len(samples)//2
    top=[];seams=0;seam_sum=0;other_sum=0;max_seam=0
    for frame in range(1,n):
        i=frame*2
        delta=max(abs(samples[i]-samples[i-2]),abs(samples[i+1]-samples[i-1]))
        item=(delta,frame)
        if len(top)<100:heapq.heappush(top,item)
        elif item>top[0]:heapq.heapreplace(top,item)
        if (frame-prefix_frames)%block_frames==0:
            seams+=1;seam_sum+=delta;max_seam=max(max_seam,delta)
        else:other_sum+=delta
    return dict(path=str(path),format='S16LE stereo',rate=rate,frames=n,seconds=n/rate,
                block_frames=block_frames,prefix_frames=prefix_frames,
                peak=max(abs(v) for v in samples),clipped_samples=sum(abs(v)>=32760 for v in samples),
                top100_at_seam=sum((f-prefix_frames)%block_frames==0 for v,f in top),
                mean_seam_jump=seam_sum/max(seams,1),max_seam_jump=max_seam,
                mean_other_jump=other_sum/max(n-1-seams,1))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pcm',type=Path,nargs='+');p.add_argument('--rate',type=int,default=44100)
    p.add_argument('--block-frames',type=int,required=True)
    p.add_argument('--prefix-frames',type=int,default=0);p.add_argument('--output',type=Path)
    a=p.parse_args()
    if a.rate<=0 or a.block_frames<=0 or a.prefix_frames<0:p.error('Invalid PCM geometry')
    report=[analyze(path,a.rate,a.block_frames,a.prefix_frames) for path in a.pcm]
    text=json.dumps(report,indent=2)+'\n';print(text,end='')
    if a.output:a.output.write_text(text)
if __name__=='__main__':main()
