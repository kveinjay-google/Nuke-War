"""Execute actual window backend flags for mobile/desktop variants."""
from pathlib import Path
import subprocess, tempfile
root=Path(__file__).resolve().parents[1]
s=(root/'tools/x86recomp/src/runtime/hle/present.cpp').read_text()
a=s.index('uint64_t GfxWindowFlags()'); b=s.index('std::unique_ptr',a)
body=s[a:b]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)
 for ios in (False,True):
  for backend in ('Gpu','D3D9'):
   fixture='#include <cstdint>\nnamespace gfx { enum class Backend {Gpu,D3D9}; }\nconstexpr uint64_t SDL_WINDOW_METAL=1,SDL_WINDOW_VULKAN=2,SDL_WINDOW_BORDERLESS=4;\n'
   fixture+=f'gfx::Backend GfxBackend() {{return gfx::Backend::{backend};}}\n'+body
   fixture+=f'int main() {{ auto f=GfxWindowFlags(); return bool(f & SDL_WINDOW_BORDERLESS)!={str(ios).lower()}; }}'
   (p/'test.cpp').write_text(fixture)
   subprocess.run(['clang++','-D__APPLE__']+(['-DSDL_PLATFORM_IOS'] if ios else [])+[str(p/'test.cpp'),'-o',str(p/'test')],check=True)
   subprocess.run([str(p/'test')],check=True)
print('PASS iOS always borderless; desktop backend flags preserved')
