#include <gmpxx.h>
#include <iostream>
#include <vector>
#include <cassert>
#include <chrono>
using Z=mpz_class;
using V=std::vector<Z>;
int N;
struct Conv{
 int out,in,k,shift; V w;
 Conv(){std::cin>>out>>in>>k>>shift;assert(k==3);w.resize(out*in*3);for(auto &z:w){std::cin>>z;assert(!std::cin.fail());}}
 V f(const V&x, int start, const V&bulk)const{
  assert(x.size()==in*N);V y(out*N);
  // For positions outside right dependency cone, exact fixed-lattice homogeneous value.
  // Precondition start>=1, valid rows at start can use left neighbor known homogeneous.
  for(int o=0;o<out;o++)for(int i=0;i<start;i++)y[o*N+i]=bulk[o];
  // sparse support: each nonzero input contributes to each output and each tap.
  for(int a=0;a<in;a++){
   for(int i=std::max(0,start-1);i<N;i++){
    auto &z=x[a*N+i]; if(z==0)continue;
    for(int k=0;k<3;k++){
     int j=i-k+1;if(j<start||j>=N)continue;
     for(int o=0;o<out;o++){
      const Z &c=w[(o*in+a)*3+k];if(c!=0)mpz_addmul(y[o*N+j].get_mpz_t(),z.get_mpz_t(),c.get_mpz_t());
     }
    }
   }
  }
  for(int o=0;o<out;o++)for(int i=start;i<N;i++)mpz_fdiv_q_2exp(y[o*N+i].get_mpz_t(),y[o*N+i].get_mpz_t(),shift);
  return y;
 }
 V homogeneous(const V &x)const{
  assert(x.size()==in);V y(out);
  for(int o=0;o<out;o++){
   Z v=0;for(int a=0;a<in;a++)for(int k=0;k<3;k++){const Z &c=w[(o*in+a)*3+k];if(c!=0)mpz_addmul(v.get_mpz_t(),x[a].get_mpz_t(),c.get_mpz_t());}
   mpz_fdiv_q_2exp(y[o].get_mpz_t(),v.get_mpz_t(),shift);
  }return y;
 }
};
void relu(V&x){for(auto&z:x)if(z<0)z=0;}
V block(const Conv&a,const Conv&b,const V&x,V&h,int &start){V h0=a.homogeneous(h);V y=a.f(x,--start,h0);relu(y);relu(h0);V h1=b.homogeneous(h0);y=b.f(y,--start,h1);for(size_t j=0;j<y.size();j++)y[j]+=x[j];for(size_t j=0;j<h1.size();j++)h1[j]+=h[j];relu(y);relu(h1);h=std::move(h1);return y;}
V fullblock(const Conv&a,const Conv&b,const V&x){V ghost;V h=a.f(x,0,ghost);relu(h);h=b.f(h,0,ghost);for(size_t j=0;j<h.size();j++)h[j]+=x[j];relu(h);return h;}
int main(){
 int p,T;std::cin>>p>>T>>N;
 Conv proj,rec,a,b,c,d,ha,hb,hc;
 Z Eproj,L,eta,head_L,head_eta;std::cin>>Eproj>>L>>eta>>head_L>>head_eta;
 V center(N*64);for(auto &z:center)std::cin>>z;
 Z unit=Z(1)<<p,half=-unit/2;V x(N,half),ghost;V h=proj.f(x,0,ghost);relu(h);
 Z E=Eproj;
 for(int t=0;t<T;t++){
  V z=h;z.insert(z.end(),x.begin(),x.end());h=rec.f(z,0,ghost);relu(h);h=fullblock(a,b,h);h=fullblock(c,d,h);E=L*E+eta;
  if((t+1)%32==0)std::cerr<<"done "<<t+1<<std::endl;
 }
 Z mx=0;for(size_t j=0;j<h.size();j++){Z diff=abs(h[j]-center[j]);if(diff>mx)mx=diff;}
 Z bound=mx+E;std::cout<<"ticks "<<T<<" width "<<N<<" distance_num "<<bound<<" distance_den "<<unit<<" pass "<<(bound*100000000<=unit)<<std::endl;
}
