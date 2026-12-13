#!/usr/bin/env python3
"""Exercise the actual embedded upload JavaScript against a minimal DOM/XHR boundary."""
from pathlib import Path
import subprocess, tempfile
root=Path(__file__).resolve().parents[1]
page=(root/'platform/ios/game/LauncherUploadPage.h').read_text()
script=page.split('<script>',1)[1].split('</script>',1)[0]
harness=r'''
const vm=require('node:vm'),assert=require('node:assert/strict');
function session(kindValue,name){
 const elements={};for(const id of ['kind','file','upload','status','progress','hint'])elements[id]={value:'',disabled:false,files:[],addEventListener(event,fn){this[event]=fn;}};
 const requests=[];class Request{constructor(){this.upload={};}open(method,path){this.method=method;this.path=path;}send(file){this.file=file;requests.push(this);}}
 elements.kind.value='game';
 const context={document:{getElementById:id=>elements[id]},location:{pathname:'/test-token'},XMLHttpRequest:Request};vm.runInNewContext(SOURCE,context);
 elements.kind.value=kindValue;elements.kind.change();elements.file.files=[{name}];elements.upload.click();return {elements,requests};
}
for(const [kind,name,route] of [['game','Game.ZIP',''],['maps','地图.W3X','/maps/w3x'],['maps','Test.w3m','/maps/w3m'],['maps','Maps.zip','/maps/zip'],['campaigns','Story.w3n','/campaigns/w3n'],['campaigns','Stories.zip','/campaigns/zip']]){
 const {elements,requests}=session(kind,name);assert.equal(requests.length,1);assert.equal(requests[0].path,'/test-token'+route);assert.equal(requests[0].method,'POST');assert.equal(requests[0].file.name,name);assert.equal(elements.kind.disabled,true);
 requests[0].upload.onprogress({lengthComputable:true,loaded:5,total:10});assert.equal(elements.progress.value,50);
 requests[0].status=200;requests[0].responseText='Received; validate on device';requests[0].onload();assert.equal(elements.status.textContent,'Received; validate on device');assert.equal(elements.upload.disabled,true);
}
for(const [kind,name] of [['game','a.w3x'],['maps','a.w3n'],['campaigns','a.w3x'],['maps','a.exe']])assert.equal(session(kind,name).requests.length,0,'reject wrong extension');
const failed=session('maps','a.zip');failed.requests[0].onerror();assert.equal(failed.elements.upload.disabled,false);
console.log('PASS web type selection, routes, Unicode names, validation, progress and retry');
'''
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'page.cjs';p.write_text('const SOURCE='+__import__('json').dumps(script)+';\n'+harness)
 subprocess.run(['node',str(p)],check=True,timeout=15)
