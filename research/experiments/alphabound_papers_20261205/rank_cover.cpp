#define main unused_census_entry
#include "../alphabound_residual_20261205/census.cpp"
#undef main

template<int N> int demand(const Rows<N>& rows, unsigned subset){
    unsigned pivots[N]={};int r=0;
    for(int i=0;i<N;i++){
        unsigned x=rows[i]&((subset>>i&1)?~subset:subset);
        while(x){
            int j=__builtin_ctz(x);
            if(!pivots[j]){pivots[j]=x;++r;break;}
            x^=pivots[j];
        }
    }
    return r;
}
template<int N> void verify(){
    constexpr unsigned full=(1u<<N)-1;
    unsigned identity=0;
    for(int i=0;i<N;i++)identity|=1u<<(i*(N+1));
    std::vector<int8_t> dist(1u<<(N*N),-1);dist[identity]=0;
    std::vector<unsigned> q{identity};std::vector<Cut<N>> cuts;
    for(int i=1;i<N;i++)cuts.emplace_back(i);
    long checks=0,rank_exact=0,portfolio=0,quotient_exact=0;
    for(size_t p=0;p<q.size();p++){
        unsigned m=q[p];Rows<N> rows{};Map packed=0;
        for(int i=0;i<N;i++){
            rows[i]=(m>>(N*i))&full;packed|=Map(rows[i])<<(6*i);
            for(int j: {i-1,i+1})if(j>=0 && j<N){
                unsigned next=m^(rows[i]<<(N*j));
                if(dist[next]<0){dist[next]=dist[m]+1;q.push_back(next);}
            }
        }
        int rank=0,cost=0,prefix[N-1];
        for(int i=0;i<N-1;i++){
            auto v=cuts[i].table.at(cuts[i].key(rows));
            prefix[i]=demand<N>(rows,(1u<<(i+1))-1);assert(prefix[i]==v.rank);
            rank+=prefix[i];cost+=v.cost;
        }
        for(unsigned s=1;s<full;s+=2){ // one representative of each complementary pair
            int cover=0;
            for(int i=0;i<N-1;i++)if(((s>>i)^(s>>(i+1)))&1)cover+=prefix[i];
            assert(cover>=demand<N>(rows,s));++checks;
        }
        int base=std::max({rank,bound<N>(packed,true),lmc_bound<N>(packed,transpose_map<N>(packed))});
        rank_exact+=rank==dist[m];portfolio+=base==dist[m];quotient_exact+=std::max(base,cost)==dist[m];
        assert(std::max(base,cost)<=dist[m]);
    }
    std::cout<<N<<" "<<q.size()<<" "<<checks<<" "<<rank_exact<<" "<<portfolio<<" "<<quotient_exact<<std::endl;
}
int main(){verify<4>();verify<5>();}
