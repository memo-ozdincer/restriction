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
int main(){
 int p,T;std::cin>>p>>T>>N;
 Conv proj,rec,a,b,c,d,ha,hb,hc;
 Z Eproj,L,eta,head_L,head_eta;std::cin>>Eproj>>L>>eta>>head_L>>head_eta;
 int B;std::cin>>B;V center(B*64);for(auto &z:center)std::cin>>z;
 Z unit=Z(1)<<p, half=-unit/2;V x(N,half),xb(1,half);
 int begin=N-1;
 V h0=proj.homogeneous(xb);V h=proj.f(x,begin,h0);relu(h0);relu(h);
 Z E=Eproj;
 for(int t=0;t<=T;t++){
  if(t==64||t==128||t==256){
   // Head dependency cone only last 5 sites; exact values outside start irrelevant.
   V x0=ha.homogeneous(h0);auto y=ha.f(h,N-4,x0);relu(y);relu(x0);
   V x1=hb.homogeneous(x0);y=hb.f(y,N-3,x1);relu(y);relu(x1);
   V x2=hc.homogeneous(x1);y=hc.f(y,N-2,x2);
   Z err=head_L*E+head_eta;
   std::cout<<"tick "<<t<<" E "<<err<<" scale "<<unit<<" margins "<<y[N-2]-y[2*N-2]<<" "<<y[N-1]-y[2*N-1]<<" strict "<<((y[N-2]-y[2*N-2]+2*err<0)&&(y[N-1]-y[2*N-1]+2*err<0))<<std::endl;
  }
  if(t==T){
   // Outside begin, both exact trajectories are identical by causality; d*=0 there.
   Z maxnum=0;int maxden=0,maxdist=0,maxchannel=0;Z power=1;
   for(int dist=0;dist<N-begin;dist++){
    int j=N-1-dist;
    for(int a=0;a<64;a++){
     Z target=dist<B?center[a*B+(B-1-dist)]:Z(0);
     Z n=(abs(h[a*N+j]-h0[a]-target)+2*E)*power;
     if((n<<maxden)>(maxnum<<dist)){maxnum=n;maxden=dist;maxdist=dist;maxchannel=a;}
    }
    power*=3;
   }
   Z denom=unit<<maxden;
   bool pass=maxnum*1000000<=denom;
   std::cout<<"weighted_entry "<<t<<" distance_num "<<maxnum<<" distance_den "<<denom<<" site_depth "<<maxdist<<" channel "<<maxchannel<<" pass "<<pass<<std::endl;
   break;
  }
  V z=h;z.insert(z.end(),x.begin(),x.end());V z0=h0;z0.push_back(half);
  h0=rec.homogeneous(z0);h=rec.f(z,--begin,h0);relu(h0);relu(h);
  h=block(a,b,h,h0,begin);h=block(c,d,h,h0,begin);
  E=L*E+eta;
  if((t+1)%32==0)std::cerr<<"done "<<t+1<<" begin "<<begin<<std::endl;
 }
}
