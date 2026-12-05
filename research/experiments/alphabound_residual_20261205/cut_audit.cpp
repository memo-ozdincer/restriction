// Independently compare quotient distances to 0-1 BFS on labeled GL4 maps.
#define main census_entry
#include "census.cpp"
#undef main
#include <deque>
#include <fstream>

template<int N> void audit(std::ostream& out){
    for(int s=1;s<N;s++){
        Cut<N> cut(s);
        std::vector<Map> keys;
        for(auto item:cut.table) keys.push_back(item.first);
        std::sort(keys.begin(),keys.end());
        for(auto k:keys){
            auto v=cut.table.at(k);
            out<<N<<" "<<s<<" "<<k<<" "<<v.cost<<" "<<v.rank<<"\n";
        }
        if(N!=4) continue;
        U id=0;for(int i=0;i<N;i++) id|=U(1)<<(i*(N+1));
        std::vector<int> d(1u<<(N*N),9999);d[id]=0;
        std::deque<U> queue{id};
        while(!queue.empty()){
            auto m=queue.front();queue.pop_front();
            for(int i=0;i<N;i++) for(int j=0;j<N;j++) if(i!=j){
                U v=m^(((m>>(N*i))&((1u<<N)-1))<<(N*j));
                int cost=(i<s)!=(j<s);
                if(d[v]>d[m]+cost){
                    d[v]=d[m]+cost;
                    if(cost)queue.push_back(v);else queue.push_front(v);
                }
            }
        }
        int checked=0;
        for(U m=0;m<d.size();m++) if(d[m]!=9999){
            Rows<N> a;for(int i=0;i<N;i++) a[i]=(m>>(N*i))&((1u<<N)-1);
            assert(cut.table.at(cut.key(a)).cost==d[m]);checked++;
        }
        assert(checked==20160);
    }
}
int main(){audit<4>(std::cout);audit<5>(std::cout);}
