#!/usr/bin/env python3
"""Production wsock32 handlers against real bounded loopback UDP/TCP sockets.

The shim supplies only guest memory/registration, never network calls. Expected
ABI/errors follow Microsoft Winsock 1.1 (wsock32.spec ordinals), not BSD layouts.
"""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
X86 = Path(os.environ.get('REFROZEN_X86RECOMP', ROOT / 'tools/x86recomp'))
OUT = ROOT / 'build/winsock-lan-tests'
shim = OUT / 'shim/runtime/hle'
shim.mkdir(parents=True, exist_ok=True)
header = r'''
#pragma once
#include <cstdint>
#include <cstring>
#include <map>
#include <string>
#include <vector>
namespace recomp {
struct Ctx { uint32_t args[8]{}; };
enum class Prot : uint8_t { R=1, RW=3 };
inline uint8_t memory[1<<20]{};
struct Mem { uint32_t invalid_page=UINT32_MAX;
 bool IsCommitted(uint32_t p) { return p>=4096 && p<sizeof(memory) && (p&~4095u)!=invalid_page; }
  Prot QueryProt(uint32_t) { return Prot::RW; } };
struct Proc { Mem mem; }; inline Proc proc; inline Proc* g_proc=&proc;
namespace lazy { inline void Touch(uint32_t,uint32_t) {} }
namespace hle {
using Fn=uint32_t(*)(Ctx&);
inline auto& registry() { static std::map<std::string,Fn> r; return r; }
struct Registrar { Registrar(const char*,const char* n,int,Fn f){registry()[n]=f;} };
inline void* GPtr(uint32_t p){return memory+p;}
inline uint8_t Rd8(uint32_t p){return memory[p];}
inline uint16_t Rd16(uint32_t p){uint16_t x;std::memcpy(&x,memory+p,2);return x;}
inline uint32_t Rd32(uint32_t p){uint32_t x;std::memcpy(&x,memory+p,4);return x;}
inline void Wr8(uint32_t p,uint8_t x){memory[p]=x;}
inline void Wr16(uint32_t p,uint16_t x){std::memcpy(memory+p,&x,2);}
inline void Wr32(uint32_t p,uint32_t x){std::memcpy(memory+p,&x,4);}
inline void PutStr(uint32_t p,const std::string& x){std::memcpy(memory+p,x.c_str(),x.size()+1);}
inline void PutWStr(uint32_t,const std::string&){}
inline std::string GStr(uint32_t p){return reinterpret_cast<char*>(memory+p);}
inline std::string HostPath(const std::string& p,int=0){return p;}
inline void MakeDirs(const std::string&){}
struct PathAccess { static constexpr int kWrite=1; };
struct Thread { uint32_t tid=1,teb=0x30000; }; inline Thread thread;
inline Thread* CurrentThread(){return &thread;}
inline void SetLastError(uint32_t x){Wr32(thread.teb+0x34,x);}
inline uint32_t HeapAllocProcess(uint32_t n,bool){static uint32_t p=0x10000;uint32_t r=p;p+=n;return r;}
inline uint32_t Arg(const Ctx& c,int i){return c.args[i];}
template<class... T> void WarnF(const char*,T...){}
namespace win32 { inline constexpr uint32_t kEInvalidArg=0x80070057,kErrorAlreadyExists=183,kErrorFileExists=80,kErrorSuccess=0; }
}}
#define HLE_NAMED(dll,name,id,n) static uint32_t hle_##id(recomp::Ctx&); static recomp::hle::Registrar reg_##id(dll,name,n,hle_##id); static uint32_t hle_##id([[maybe_unused]] recomp::Ctx& c)
#define HLE(dll,id,n) HLE_NAMED(dll,#id,id,n)
'''
# Use the same production kernel handles and completion ports as the IOCP
# regression; transport tests must not acquire a second fake socket table.
import runpy
runpy.run_path(str(ROOT/'tests/test_winsock_iocp.py'),
               init_globals={'WINSOCK_CASE': 'lan'}, run_name='__main__')
