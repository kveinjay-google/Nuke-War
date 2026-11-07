#pragma once
#include <atomic>
#include <thread>
#include <functional>
#include <string>
#include <fstream>
#include <array>
#include <sys/socket.h>
#include <netinet/in.h>
#include <unistd.h>
#include <poll.h>
#include <charconv>
#include <chrono>
namespace refrozen::ios {
// One serial worker, one bounded upload. Stop closes the listener after joining;
// poll/recv deadlines make shutdown bounded without racing descriptor reuse.
class LauncherUpload {
 std::atomic<bool> stopped{true};std::thread worker;int listener=-1;
 bool sendText(int fd,const std::string& body,const char* status="200 OK"){
  std::string bytes=std::string("HTTP/1.1 ")+status+"\r\nConnection: close\r\nContent-Type: text/html; charset=utf-8\r\nCache-Control: no-store\r\nContent-Length: "+std::to_string(body.size())+"\r\n\r\n"+body;
  for(size_t n=0;n<bytes.size()&&!stopped;){auto wrote=send(fd,bytes.data()+n,bytes.size()-n,0);if(wrote<=0)return false;n+=wrote;}return true;
 }
 public:
 uint16_t port=0;~LauncherUpload(){stop();}
 void stop(){stopped=true;if(worker.joinable())worker.join();if(listener>=0){close(listener);listener=-1;}port=0;}
 bool start(const std::string& token,const std::string& file,uint64_t maxBytes,std::function<void(bool,std::string)> completion){
  stop();listener=socket(AF_INET,SOCK_STREAM,0);if(listener<0)return false;
  sockaddr_in address{};address.sin_family=AF_INET;address.sin_addr.s_addr=htonl(INADDR_ANY);address.sin_port=0;
  if(bind(listener,(sockaddr*)&address,sizeof address)||listen(listener,1)){stop();return false;}socklen_t len=sizeof address;
  if(getsockname(listener,(sockaddr*)&address,&len)){stop();return false;}port=ntohs(address.sin_port);stopped=false;
  try{worker=std::thread([=,this]{
   while(!stopped){pollfd p{listener,POLLIN,0};if(poll(&p,1,200)<=0)continue;int fd=accept(listener,nullptr,nullptr);if(fd<0)continue;
    timeval timeout{1,0};setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,sizeof timeout);setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,sizeof timeout);
#ifdef SO_NOSIGPIPE
    int yes=1;setsockopt(fd,SOL_SOCKET,SO_NOSIGPIPE,&yes,sizeof yes);
#endif
    auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(30);
    std::string header;char c;while(std::chrono::steady_clock::now()<deadline&&header.size()<8192&&!stopped&&header.find("\r\n\r\n")==std::string::npos){pollfd ready{fd,POLLIN,0};int available=poll(&ready,1,200);if(!available)continue;if(available<0||recv(fd,&c,1,0)!=1)break;header+=c;}
    const std::string route="/"+token;
    if(header.starts_with("GET "+route+" HTTP/1.1\r\n")){
     sendText(fd,"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>reFrozen</title><style>body{background:#0b1926;color:#e5d4a5;font:20px system-ui;max-width:640px;margin:8vh auto;padding:24px}button,input{font:inherit;margin:16px 0}progress{width:100%}</style><h1>reFrozen · 冰封王座</h1><p>选择完整 TFT 1.26a ZIP / Select your complete TFT 1.26a ZIP.</p><input id=f type=file accept='.zip'><br><button id=b>传输 / Upload</button><progress id=p max=100 value=0></progress><p id=s>保持设备解锁 / Keep the device unlocked</p><script>b.onclick=()=>{if(!f.files[0])return;b.disabled=true;let x=new XMLHttpRequest();x.open('POST',location.pathname);x.upload.onprogress=e=>{if(e.lengthComputable)p.value=e.loaded/e.total*100};x.onload=()=>{s.textContent=x.responseText;b.disabled=false};x.onerror=()=>{s.textContent='连接中断 / Connection interrupted';b.disabled=false};x.send(f.files[0])}</script>");close(fd);continue;
    }
    bool valid=header.ends_with("\r\n\r\n")&&header.starts_with("POST "+route+" HTTP/1.1\r\n");uint64_t bytes=0;bool lengthFound=false;
    size_t pos=header.find("\r\n")+2;
    while(valid&&pos<header.size()-2){auto next=header.find("\r\n",pos);auto line=header.substr(pos,next-pos);pos=next+2;for(char& x:line)if(x>='A'&&x<='Z')x+=32;
     if(line.starts_with("transfer-encoding:")||line.starts_with("expect:"))valid=false;
     if(line.starts_with("content-length:")){if(lengthFound){valid=false;break;}lengthFound=true;auto value=line.substr(15);auto first=value.find_first_not_of(' ');if(first==value.npos){valid=false;break;}value.erase(0,first);auto result=std::from_chars(value.data(),value.data()+value.size(),bytes);valid=result.ec==std::errc()&&result.ptr==value.data()+value.size();}
    }
    if(!valid||!lengthFound||!bytes||bytes>maxBytes){sendText(fd,"Invalid request or upload size / 请求或大小无效","400 Bad Request");close(fd);continue;}
    // This destination is an App-generated UUID, never a request pathname.
    std::ofstream out(file,std::ios::binary);bool ok=bool(out);uint64_t left=bytes;std::array<char,65536> buffer{};
    auto uploadDeadline=std::chrono::steady_clock::now()+std::chrono::minutes(30);
    auto activity=std::chrono::steady_clock::now();
    while(ok&&left&&!stopped&&std::chrono::steady_clock::now()<uploadDeadline){pollfd ready{fd,POLLIN,0};int available=poll(&ready,1,200);if(!available){if(std::chrono::steady_clock::now()-activity>std::chrono::seconds(30))ok=false;continue;}if(available<0){ok=false;break;}auto got=recv(fd,buffer.data(),std::min<uint64_t>(left,buffer.size()),0);if(got<=0){ok=false;break;}out.write(buffer.data(),got);ok=bool(out);left-=got;activity=std::chrono::steady_clock::now();}
    out.close();ok=ok&&bool(out)&&!left&&!stopped;sendText(fd,ok?"Received. Validate on device / 已接收，请查看设备校验结果":"Upload interrupted / 传输中断",ok?"200 OK":"400 Bad Request");close(fd);
    if(!stopped)completion(ok,file);if(ok){stopped=true;break;}
   }
  });}catch(const std::system_error&){stop();return false;}return true;
 }
};
}
