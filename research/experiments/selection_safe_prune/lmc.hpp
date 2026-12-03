// Bu, Fan and Joo, arXiv:2408.07898, Theorem 5.3.
template<int N> int lmc_bound(Map m, Map mt) {
    int a[N], inv[N], original[N], edge_adj[N], vertex_adj[N];
    for (int i=0;i<N;i++){
        original[i]=a[i]=(m>>(6*i))&63;
        inv[i]=1<<i;
        vertex_adj[i]=a[i]|((mt>>(6*i))&63);
        edge_adj[i]=0;
        // Connected row vertices in the bipartite support graph share a column.
        for(unsigned cols=a[i];cols;cols&=cols-1)
            edge_adj[i]|=(mt>>(6*__builtin_ctz(cols)))&63;
    }
    auto components=[](const int* adj){
        unsigned left=(1<<N)-1;
        int count=0;
        while(left){
            ++count;
            unsigned frontier=left&-left;
            left^=frontier;
            while(frontier){
                unsigned next=0;
                for(unsigned bits=frontier;bits;bits&=bits-1)next|=adj[__builtin_ctz(bits)];
                frontier=next&left;left^=frontier;
            }
        }
        return count;
    };
    int v=components(vertex_adj), e=components(edge_adj);
    for(int j=0;j<N;j++){
        if(!(a[j]&(1<<j))){
            int p=j+1;while(!(a[p]&(1<<j)))++p;
            std::swap(a[j],a[p]);std::swap(inv[j],inv[p]);
        }
        for(int i=0;i<N;i++)if(i!=j && (a[i]&(1<<j))){a[i]^=a[j];inv[i]^=inv[j];}
    }
    Map im=0;int zm=0,zi=0;
    for(int i=0;i<N;i++){im|=Map(inv[i])<<(6*i);zm+=!(original[i]&(1<<i));zi+=!(inv[i]&(1<<i));}
    Map id=0;for(int i=0;i<N;i++)id|=Map(1)<<(7*i);
    Map aux=(m&transpose_map<N>(im))^id;
    auto cperfect=[](Map rows){
        Map odd=0;int pairs=0,empty=0;
        for(int i=0;i<N;i++){
            int x=(rows>>(6*i))&63;
            if(!x){++empty;continue;}
            Map bit=Map(1)<<x;pairs+=(odd&bit)!=0;odd^=bit;
        }
        return (N+2*empty+pairs)/3;
    };
    return N-v+std::max({N-std::min(cperfect(aux),cperfect(transpose_map<N>(aux)))+e-v,zm,zi});
}
