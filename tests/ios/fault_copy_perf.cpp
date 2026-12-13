#include <array>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstddef>
extern "C" void rf_faultable_copy(void*,const void*,size_t);
extern "C" void rf_faultable_copy_reference(void*,const void*,size_t);
using Copy=void(*)(void*,const void*,size_t);
double measure(Copy fn) {
 std::array<unsigned char,64> src{},dst{};
 auto start=std::chrono::steady_clock::now();
 for(unsigned i=0;i<2000000;++i) {fn(dst.data()+1,src.data()+3,4);fn(dst.data()+2,src.data()+1,8);fn(dst.data()+3,src.data()+2,16);}
 auto ns=std::chrono::duration<double,std::nano>(std::chrono::steady_clock::now()-start).count();
 return ns;
}
int main(){double best=10;for(int i=0;i<3;++i){double a=measure(rf_faultable_copy_reference),b=measure(rf_faultable_copy);best=std::min(best,b/a);std::printf("reference_ns=%.0f candidate_ns=%.0f ratio=%.3f\n",a,b,b/a);}std::printf("best_ratio=%.3f (measurement only; no timing acceptance gate)\n",best);return 0;}
