#!/usr/bin/env python3
"""Execute bounded persistent log storage with O2 and sanitizers, no device."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
tree = Path(os.environ.get('REFROZEN_X86RECOMP', ROOT / 'tools/x86recomp')).parent
source = tree / 'platform/ios/game' if 'REFROZEN_X86RECOMP' in os.environ else ROOT / 'platform/ios/game'
out = ROOT / 'build/diagnostic-log-tests'
out.mkdir(parents=True, exist_ok=True)
fixture = r'''
#include "DiagnosticLogStore.h"
#include <filesystem>
#include <fstream>
#include <cstdlib>
#include <iterator>
using namespace refrozen::ios;
void check(bool ok,const char* name){if(!ok){fprintf(stderr,"FAIL %s\n",name);exit(1);}}
std::string contents(const std::filesystem::path& p){std::ifstream f(p);return {std::istreambuf_iterator<char>(f),{}};}
int main(){
 char pattern[]="/tmp/nukewar-log-test-XXXXXX";
 auto root=std::filesystem::path(mkdtemp(pattern));
 int target=open("/dev/null",O_WRONLY);
 DiagnosticLogStore log;
 check(log.start(root,128,target),"start log");
 check(write(target,"start-marker\n",13)==13,"write first");
 check(!log.rotate(),"small logs stay");
 std::string fill(150,'a');write(target,fill.data(),fill.size());
 check(log.rotate(),"large log rotates");
 write(target,"middle-marker\n",14);write(target,fill.data(),fill.size());check(log.rotate(),"second rotation");
 write(target,"old-tail\n",9);write(target,fill.data(),fill.size());check(log.rotate(),"tail wrap");
 write(target,"latest-marker\n",14);
 check(contents(root/"part0.log").find("start-marker")!=std::string::npos,"keep startup");
 check(contents(root/"part1.log").find("latest-marker")!=std::string::npos,"keep latest");
 check(contents(root/"part1.log").find("middle-marker")==std::string::npos,"reuse tail slots");
 int report=open((root/"report.txt").c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);
 check(AppendDiagnosticFile(report,root/"part0.log",32),"export tail");
 close(report);
 auto exported=contents(root/"report.txt");
 check(exported.find("omitted")!=std::string::npos&&exported.find(std::string(32,'a'))!=std::string::npos,"report truncation explicit");
 check(exported.size()<512,"export bounded");
 check(exported.find(std::string(33,'a'))==std::string::npos,"export tail bound");
 std::ofstream(root/"secret.txt")<<"not-for-export";
 symlink((root/"secret.txt").c_str(),(root/"link.log").c_str());
 report=open((root/"safe.txt").c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);
 check(AppendDiagnosticFile(report,root/"link.log",128),"skip unsafe file");
 check(AppendDiagnosticFile(report,root/"missing.log",128),"skip missing file");close(report);
 check(contents(root/"safe.txt").find("not-for-export")==std::string::npos,"symlink excluded");
 // A failed rotation must retain the existing writable descriptor.
 std::filesystem::rename(root/"part2.log",root/"saved-part2.log");
 symlink((root/"secret.txt").c_str(),(root/"part2.log").c_str());
 write(target,fill.data(),fill.size());check(!log.rotate(),"rotation failure reported");
 write(target,"after-failure\n",14);
 check(contents(root/"part1.log").find("after-failure")!=std::string::npos,"failed rotate preserves output");
 close(target);std::filesystem::remove_all(root);
 puts("PASS persistent log rotation, bounded export and safe failure");
}
'''
(out / 'fixture.cpp').write_text(fixture)
cmd = ['xcrun', 'clang++', '-std=c++20', '-O2', '-g', '-fsanitize=address,undefined',
       '-Wall', '-Wextra', '-Werror', '-I'+str(source), str(out/'fixture.cpp'), '-o', str(out/'test')]
result = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
print(result.stdout+result.stderr)
if result.returncode:
    sys.exit(result.returncode)
sys.exit(subprocess.run([sys.executable, '-I', str(ROOT/'scripts/ios/run_bounded.py'),
                         '--seconds', '15', '--threads', '8', str(out/'test')], timeout=20).returncode)
