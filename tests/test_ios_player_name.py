#!/usr/bin/env python3
"""Compile the real game config with a small runtime boundary; no game data."""
from pathlib import Path
import subprocess, os
root=Path(os.environ.get("REFROZEN_ROOT",Path(__file__).resolve().parents[1]))
out=root/'build/player-name-test';out.mkdir(exist_ok=True)
(out/'runtime').mkdir(exist_ok=True)
(out/'runtime/runtime.h').write_text('''#pragma once
#include <string>
#include <vector>
namespace recomp {
struct GameConfig {struct S {std::string key,name,value;};struct D {std::string key,name;unsigned value;};struct M {std::string name;};std::string id,guest_dir,exe_name;std::vector<S> registry;std::vector<D> registry_dwords,registry_overrides;std::vector<M> lifted_dlls;};
inline int RunProcess(GameConfig,const std::string&,const std::string&,const std::string&){return 0;}
}
''')
(out/'test.cpp').write_text('''#define main unused_game_main
#define REFROZEN_DEFAULT_GAME_DIR ""
#include "'''+str(root/'src/main.cpp')+r'''"
#undef main
#include <cassert>
#include <unistd.h>
#undef assert
#define assert(expr) do { if(!(expr)) { std::fprintf(stderr,"FAIL %s\\n",#expr);std::exit(1); } } while(false)
namespace refrozen::touch {void ResetTouchGameQueue(){} void RegisterTouchCancel(){}}
namespace refrozen::ios::popup {void install(){} void setEnabled(bool){}}
#include <iostream>
int main(){
 using refrozen::ios::playerRegistry;
 const std::string key="[hkcu\\software\\blizzard entertainment\\warcraft iii\\string]\n";
 auto updated=playerRegistry(key+"userlocal\t1\t00\nother\t1\t616200\n");
 assert(updated&&*updated==key+"userlocal\t1\t4e756b65486f757200\nother\t1\t616200\n");
 assert(!playerRegistry(key+"userlocal\t1\t416c69636500\n"));
 assert(!playerRegistry(key+"userlocal\t1\tbroken\n"));
 assert(playerRegistry(key+"userlocal\t1\t576f726c644564697400\n"));
 assert(playerRegistry(key+"userlocal\t1\t4e756b6520486f757200\n"));
 assert(playerRegistry("[another]\nuserlocal\t1\t00\n"));
 // Real I/O preserves custom names, unknown entries and idempotence.
 const auto dir=std::filesystem::temp_directory_path()/std::filesystem::path("refrozen-name-"+std::to_string(getpid()));
 std::filesystem::create_directory(dir);auto file=dir/"registry.txt";
 auto write=[&](std::string text){std::ofstream out(file);out<<text;};
 auto read=[&](){std::ifstream in(file);return std::string((std::istreambuf_iterator<char>(in)),{});};
 auto legacy=key+"userlocal\t1\t00\nother\t1\t616200\n";
 write(legacy);assert(refrozen::ios::migratePlayerName(file));assert(read()==*updated);
 assert(!refrozen::ios::migratePlayerName(file)); // already migrated, no rewrite
 auto custom=key+"userlocal\t1\t416c69636500\n";write(custom);
 assert(!refrozen::ios::migratePlayerName(file)&&read()==custom);
 write(legacy);std::ofstream(file.string()+".nukehour.tmp")<<"occupied";
 assert(!refrozen::ios::migratePlayerName(file)&&read()==legacy);
 auto link=dir/"link";std::filesystem::create_symlink(file,link);
 assert(!refrozen::ios::migratePlayerName(link)&&read()==legacy);
 std::filesystem::remove_all(dir);
 auto g=Config();unsigned count=0;for(auto& r:g.registry)if(r.name=="userlocal"){assert(r.key=="HKCU\\Software\\Blizzard Entertainment\\Warcraft III\\String");assert(r.value=="NukeHour");++count;}assert(count==1);}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-I'+str(out),str(out/'test.cpp'),'-o',str(out/'test')],check=True,timeout=30)
subprocess.run([str(out/'test')],check=True,timeout=5)
print('PASS actual Config first-run player name')
