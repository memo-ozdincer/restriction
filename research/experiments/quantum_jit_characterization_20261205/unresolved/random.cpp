#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <map>
#include <random>
#include <cstdlib>
using namespace std;
int main(int argc,char**argv){
    int index,ne; vector<array<int,2>> pairs; for(int i=0;i<6;i++)for(int j=i+1;j<6;j++) pairs.push_back({i,j});
    vector<array<int,6>> P;array<int,6> p{0,1,2,3,4,5}; do{P.push_back(p);}while(next_permutation(p.begin(),p.end()));
    map<array<int,6>,int> idx;for(int i=0;i<720;i++)idx[P[i]]=i;
    mt19937 rng(121345); int trialcap=argc>1?atoi(argv[1]):20000;
    while(cin>>index>>ne){
        vector<array<int,2>> edges(ne); int dist[6][6];for(int i=0;i<6;i++)for(int j=0;j<6;j++)dist[i][j]=i==j?0:99;
        for(auto &[a,b]:edges){cin>>a>>b;dist[a][b]=dist[b][a]=1;}
        for(int k=0;k<6;k++)for(int i=0;i<6;i++)for(int j=0;j<6;j++)dist[i][j]=min(dist[i][j],dist[i][k]+dist[k][j]);
        vector<vector<int>> nbr(720);int geom[15][720];vector<int> legal[15][720];
        for(int i=0;i<720;i++){
            auto l=P[i];for(auto [a,b]:edges){auto q=l;swap(q[a],q[b]);nbr[i].push_back(idx[q]);}
            for(int g=0;g<15;g++){auto [a,b]=pairs[g];int x=find(l.begin(),l.end(),a)-l.begin(),y=find(l.begin(),l.end(),b)-l.begin();geom[g][i]=dist[x][y];}
        }
        for(int g=0;g<15;g++)for(int i=0;i<720;i++)for(auto j:nbr[i])if(geom[g][j]<geom[g][i])legal[g][i].push_back(j);
        int diameter=0;for(auto &row:dist)for(int x:row)diameter=max(diameter,x);
        bool found=false; int calls=0;vector<int> seq;
        array<int,720> s{},r{};
        for(int t=0;t<trialcap&&!found;t++){
            if(t%48==0){s.fill(0);seq.clear();}
            int g=rng()%15;seq.push_back(g);calls++;
            for(int d=1;d<=diameter;d++)for(int i=0;i<720;i++)if(geom[g][i]==d){
                if(d==1)r[i]=s[i];else{int v=999999;for(int j:legal[g][i])v=min(v,r[j]+1);r[i]=v;}
            }
            int bad=-1;for(int i=0;i<720&&bad<0;i++)for(int j:nbr[i])if(r[i]>r[j]+1){bad=i;break;}
            if(bad>=0){
                cout<<index<<" "<<calls<<" "<<bad<<" "<<seq.size();for(auto j:seq)cout<<" "<<j;cout<<endl;found=true;break;
            }
            s=r;int m=*min_element(s.begin(),s.end());for(int &v:s)v-=m;
        }
        if(!found)cout<<index<<" "<<calls<<" -1 0"<<endl;
    }
}
