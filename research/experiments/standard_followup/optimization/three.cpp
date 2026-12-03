// Canonical three-path reconnection followed by the exact same steepest 2-opt repair.
#include <algorithm>
#include <iostream>
#include <vector>
#include <set>
using Tour=std::vector<int>;
int main(){
    int n;std::cin>>n;Tour d(n*n),root(n);
    for(int &v:d)std::cin>>v;
    for(int &v:root)std::cin>>v;
    auto dist=[&](int a,int b){return d[a*n+b];};
    auto cost=[&](const Tour &p){int v=0;for(int i=0;i<n;i++)v+=dist(p[i],p[(i+1)%n]);return v;};
    std::set<Tour> seen;
    for(int a=0;a<n;++a)for(int b=a+1;b<n;++b)for(int c=b+1;c<n;++c){
        Tour x(root.begin()+a+1,root.begin()+b+1),y(root.begin()+b+1,root.begin()+c+1);
        std::set<std::pair<int,int>> removed;
        for(int j:{a,b,c})removed.insert(std::minmax(root[j],root[(j+1)%n]));
        for(int swap=0;swap<2;++swap){
            for(int rx=0;rx<2;++rx){
                for(int ry=0;ry<2;++ry){
                    if(!removed.count(std::minmax(root[a],x.front())) && !removed.count(std::minmax(x.back(),y.front())) && !removed.count(std::minmax(y.back(),root[(c+1)%n]))){
                        Tour p(root.begin(),root.begin()+a+1);p.insert(p.end(),x.begin(),x.end());p.insert(p.end(),y.begin(),y.end());p.insert(p.end(),root.begin()+c+1,root.end());
                        Tour canon=p;
                        auto zero=std::find(canon.begin(),canon.end(),0);
                        std::rotate(canon.begin(),zero,canon.end());
                        if(canon[1]>canon.back())std::reverse(canon.begin()+1,canon.end());
                        if(seen.insert(canon).second){
                            int initial=cost(p),calls=0;
                            while(true){
                                int low=0,left=0,right=0;++calls;
                                for(int i=0;i<n;++i)for(int j=i+2;j<n;++j){
                                    if(i==0 && j==n-1)continue;
                                    int u=p[i],v=p[(i+1)%n],w=p[j],z=p[(j+1)%n];
                                    int diff=dist(u,w)+dist(v,z)-dist(u,v)-dist(w,z);
                                    if(diff<low){low=diff;left=i;right=j;}
                                }
                                if(!low)break;
                                std::reverse(p.begin()+left+1,p.begin()+right+1);
                            }
                            std::cout<<initial<<' '<<cost(p)<<' '<<calls<<'\n';
                        }
                    }
                    std::reverse(y.begin(),y.end());
                }
                std::reverse(x.begin(),x.end());
            }
            std::swap(x,y);
        }
    }
}
