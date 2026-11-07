#!/usr/bin/env python3
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parents[1];o=r/'build/text-session-test';o.mkdir(exist_ok=True)
(o/'test.cpp').write_text(r'''
#include "TouchTextSession.h"
#include <cassert>
int main(){using namespace refrozen::ios;TextSession s;
auto a=s.open(123,"Nuke Hour",15);assert(a);assert(!s.submit(a,std::string(16,'a')));assert(s.submit(a,"Air"));auto c=s.take();assert(c&&c->field==123&&c->before=="Nuke Hour"&&c->after=="Air");assert(!s.take());
a=s.open(123,"Air",15);s.cancel(a);c=s.take();assert(c&&c->before==c->after);assert(!s.submit(a,"stale"));
a=s.open(123,"Air",15);s.close(123);assert(!s.submit(a,"old"));
a=s.open(123,"Air",15);assert(s.submit(a,"new"));s.close(123);assert(!s.take());
a=s.open(123,"Air",15);auto b=s.open(456,"Other",15);assert(!s.submit(a,"stale"));assert(s.submit(b,"Other"));assert(s.take()->field==456);
a=s.open(456,"",15);assert(!s.submit(a,""));assert(!s.submit(a,std::string("a\0b",3)));assert(!s.submit(a,"a\nb"));assert(s.submit(a,"名字"));s.reset();assert(!s.take());assert(!s.submit(a,"stale"));
}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-I'+str(r/'platform/ios/game'),str(o/'test.cpp'),'-o',str(o/'test')],check=True,timeout=30)
subprocess.run([str(o/'test')],check=True,timeout=5);print('PASS text session bounds, cancel, stale focus, replacement, UTF8, exactly-once')
