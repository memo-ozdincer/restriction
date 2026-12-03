#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <stdexcept>
using namespace std;
int main(int argc,char** argv){
 if(argc!=3)return 2;ifstream f(argv[1]);int n,L;f>>n>>L;if(n<2||n>28)return 2;
 vector<pair<int,int>> gates;for(int l=0;l<L;l++){int c;f>>c;uint32_t used=0;for(int i=0;i<c;i++){int a,b;f>>a>>b;if(a<0||b>=n||a>=b||(used&(1u<<a|1u<<b)))return 3;used|=1u<<a|1u<<b;gates.emplace_back(a,b);}}
 int cap=stoi(argv[2]),found=0;uint64_t blocks=(1ull<<n)+63;blocks/=64;array<uint64_t,28> v;array<uint64_t,6> low{};
 for(int i=0;i<6;i++)for(int k=0;k<64;k++)if(k&(1<<i))low[i]|=1ull<<k;
 // Multiplicative bijection across power-of-two block indices to diversify CEGIS.
 uint64_t stride=0x9e3779b97f4a7c15ull;for(uint64_t k=0;k<blocks;k++){
  uint64_t base=((k*stride)&(blocks-1))<<6;
  for(int j=0;j<n;j++)v[j]=j<6?low[j]:(((base>>j)&1)?~0ull:0ull);
  for(auto [a,b]:gates){auto x=v[a],y=v[b];v[a]=x&y;v[b]=x|y;}
  uint64_t bad=0;for(int j=0;j<n-1;j++)bad|=v[j]&~v[j+1];if(n<6)bad&=(1ull<<(1u<<n))-1;
  while(bad){int bit=__builtin_ctzll(bad);uint64_t row=base+bit; // independent scalar replay of witness
   uint64_t y=row;for(auto [a,b]:gates)if((y>>a&1)&&!(y>>b&1))y^=1ull<<a|1ull<<b;
   bool ok=true;for(int j=0;j<n-1;j++)if((y>>j&1)&&!(y>>(j+1)&1))ok=false;if(ok)return 4;
   cout<<row<<"\n";found++;if(found>=cap)return 1;bad&=bad-1;}
 }
 return found?1:0;
}
