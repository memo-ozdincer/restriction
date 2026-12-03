#include <cstdio>
#include <vector>
int main(){unsigned w;std::vector<unsigned> fixed;while(scanf("%u",&w)==1)fixed.push_back(w);
for(unsigned x=63;x<(1u<<31);){int b[3],n=0;
 for(int i=0;i<(int)fixed.size();i++)if(__builtin_popcount(x&fixed[i])>2){if(n==3){++n;break;} b[n++]=i;}
 if(n<=3){printf("%u",x);for(int j=0;j<n;j++)printf(" %d",b[j]);puts("");}
 unsigned lo=x&-x,y=x+lo;x=y+((y^x)/lo>>2);
}}
