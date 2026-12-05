// Test the equality case d=2k in the missing-control accounting argument.
template<int N> struct Saturation {
    int rows[N], delta[N], changed=0;
    Map missing=0;
    unsigned active=0;

    explicit Saturation(Map m) {
        Map endpoints=0, demands=0;
        for(int i=0;i<N;i++){
            rows[i]=(m>>(6*i))&63;
            delta[i]=rows[i]^(1<<i);
            endpoints|=(Map(1)<<rows[i])|(Map(1)<<(1<<i));
            if(delta[i]){
                demands|=Map(1)<<delta[i];
                ++changed;active|=1u<<i;
            }
        }
        missing=demands & ~endpoints;
    }

    bool assign(unsigned hosts,Map remaining,Map temps) const {
        if(!hosts)return true;
        int i=__builtin_ctz(hosts);
        Map others=0;
        for(int j=0;j<N;j++)if(i!=j)others|=(Map(1)<<rows[j])|(Map(1)<<(1<<j));
        for(Map bits=remaining;bits;bits&=bits-1){
            Map bit=bits&-bits;
            int x=__builtin_ctzll(bit);
            Map controls=others|(temps^bit);
            if(!((controls>>(x^(1<<i)))&1) || !((controls>>(x^rows[i]))&1))continue;
            if(assign(hosts&(hosts-1),remaining^bit,temps))return true;
        }
        return false;
    }

    bool excludes(int budget) const {
        int k=budget-changed;
        if(k<2 || 2*k!=__builtin_popcountll(missing))return false;
        for(unsigned hosts=active;hosts;hosts=(hosts-1)&active){
            if(__builtin_popcount(hosts)!=k)continue;
            Map host_demands=0,ordinary_demands=0;
            for(int i=0;i<N;i++)if(delta[i]){
                Map bit=Map(1)<<delta[i];
                if(hosts&(1u<<i))host_demands|=bit;
                else ordinary_demands|=bit;
            }
            Map temps=missing & ordinary_demands;
            if(__builtin_popcountll(temps)!=k || (host_demands & missing)!=(missing^temps))continue;
            if(assign(hosts,temps,temps))return false;
        }
        return true;
    }
};
