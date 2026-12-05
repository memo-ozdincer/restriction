// Distances to an ordered triple of independent binary columns under row addition.
template<int N> class Projection {
    using U=uint32_t;
    static constexpr U mask=(1u<<N)-1;
    struct Subset {
        int index[3];
        uint8_t perm[1<<N];
    };
    std::vector<Subset> subsets;
    std::vector<int8_t> distances;
public:
    size_t states=0;
    Projection():distances(1u<<(3*N),-1) {
        U id=1u|(2u<<N)|(4u<<(2*N));
        std::vector<U> queue{id};
        distances[id]=0;
        U lanes=1u|(1u<<N)|(1u<<(2*N));
        for(size_t p=0;p<queue.size();++p){
            U x=queue[p];
            for(int c=0;c<N;c++){
                U pattern=(x>>c)&lanes;
                if(!pattern)continue;
                for(int t=0;t<N;t++)if(c!=t){
                    U y=x^(pattern<<t);
                    if(distances[y]>=0)continue;
                    distances[y]=distances[x]+1;
                    queue.push_back(y);
                }
            }
        }
        states=queue.size();
        assert(states==mask*(mask-1)*(mask-3));
        for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++){
            Subset s{{a,b,c},{}};
            int rename[N]={};rename[a]=0;rename[b]=1;rename[c]=2;
            int next=3;
            for(int i=0;i<N;i++)if(i!=a && i!=b && i!=c)rename[i]=next++;
            for(U x=0;x<=mask;x++)for(int i=0;i<N;i++)if(x&(1u<<i))s.perm[x]|=1u<<rename[i];
            subsets.push_back(s);
        }
    }
    // Input rows are the columns of the map whose projection is measured.
    bool exceeds(Map rows,int budget,bool all,uint64_t& probes) const {
        for(const auto& s:subsets){
            U key=0;
            for(int j=0;j<3;j++){
                U word=(rows>>(6*s.index[j]))&mask;
                key|=U(s.perm[word])<<(j*N);
            }
            ++probes;
            if(distances[key]>budget)return true;
            if(!all)break;
        }
        return false;
    }
};
