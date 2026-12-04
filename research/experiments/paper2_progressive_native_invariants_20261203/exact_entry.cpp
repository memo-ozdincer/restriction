#include <gmpxx.h>
#include <iostream>
#include <vector>
#include <cassert>
#include <chrono>
using Z=mpz_class;
using V=std::vector<Z>;
struct Conv{
 int out,in,k,shift; V w;
 Conv(){std::cin>>out>>in>>k>>shift;assert(k==3);w.resize(out*in*3);for(auto &z:w)std::cin>>z;}
 V f(const V&x)const{
  assert(x.size()==in*8);V y(out*8);
  for(int o=0;o<out;o++)for(int t=0;t<8;t++){
   Z z=0;for(int a=0;a<in;a++)for(int k=0;k<3;k++){
    int pos=t+k-1;if(pos<0||pos>=8)continue;
    mpz_addmul(z.get_mpz_t(),x[a*8+pos].get_mpz_t(),w[(o*in+a)*3+k].get_mpz_t());
   }
   mpz_fdiv_q_2exp(y[o*8+t].get_mpz_t(),z.get_mpz_t(),shift);
  }
  return y;
 }
};
void relu(V&x){for(auto&z:x)if(z<0)z=0;}
V block(const Conv&a,const Conv&b,const V&x){V h=a.f(x);relu(h);h=b.f(h);for(size_t j=0;j<h.size();j++)h[j]+=x[j];relu(h);return h;}
int main(){
 int p,ticks,n;std::cin>>p>>ticks>>n;
 Conv proj,rec,a,b,c,d;
 std::vector<V> inputs(n,V(8)),centers(n,V(512));V num(n),den(n);
 for(int i=0;i<n;i++){for(auto&z:inputs[i])std::cin>>z;for(auto&z:centers[i])std::cin>>z;std::cin>>num[i]>>den[i];}
 Z E;std::cin>>E; Z unit=Z(1)<<p;
 for(int i=0;i<n;i++){
  auto start=std::chrono::steady_clock::now();
  V x=inputs[i];for(auto &z:x)z=(2*z-1)*(unit>>1);
  V h=proj.f(x);relu(h);
  for(int t=0;t<ticks;t++){
   V hh=h;hh.insert(hh.end(),x.begin(),x.end());h=rec.f(hh);relu(h);h=block(a,b,h);h=block(c,d,h);
  }
  Z maxd=0;for(int j=0;j<512;j++){Z z=abs(h[j]-(centers[i][j]<<(p-54)));if(z>maxd)maxd=z;}
  bool ok=(maxd+E)*den[i]<=num[i]*unit;
  mpq_class dist(maxd+E,unit);dist.canonicalize();
  std::cout<<i<<" "<<ok<<" "<<dist.get_d()<<" "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<" "<<maxd<<" "<<E<<std::endl;
 }
}
