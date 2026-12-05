#pragma once
template<int N> struct TwoWrites {
    int end[N],diff[N],changed=0;
    Map others[N]{}, endpoints=0;

    explicit TwoWrites(Map m) {
        for(int i=0;i<N;++i){
            end[i]=(m>>(6*i))&63;
            diff[i]=(1<<i)^end[i];
            changed+=diff[i]!=0;
            endpoints|=bit(1<<i)|bit(end[i]);
        }
        for(int i=0;i<N;++i)for(int j=0;j<N;++j)
            if(i!=j)others[i]|=bit(1<<j)|bit(end[j]);
    }
    static Map bit(int x){return Map(1)<<x;}
    Map required(int skip,int second=-1) const {
        Map r=0;
        for(int j=0;j<N;++j)if(j!=skip && j!=second && diff[j])r|=bit(diff[j]);
        return r & ~endpoints;
    }
    bool possible() const {
        if(!required(-1))return true; // admits the zero-surplus relaxation
        for(int i=0;i<N;++i){
            Map need=required(i);
            for(Map u=others[i];u;u&=u-1){
                int x=(1<<i)^__builtin_ctzll(u);
                if(!x)continue;
                if(!(need&~bit(x)) && (others[i]&bit(x^end[i])))return true;
                if(!diff[i])continue;
                for(Map v=others[i];v;v&=v-1){
                    int y=end[i]^__builtin_ctzll(v);
                    if(y && !(need&~(bit(x)|bit(y))) && (others[i]&bit(x^y)))return true;
                }
                for(int j=0;j<N;++j)if(j!=i && diff[j]){
                    Map rest=required(i,j)&~bit(x);
                    if(rest&(rest-1))continue;
                    for(Map v=others[j]|bit(x);v;v&=v-1){
                        int y=(1<<j)^__builtin_ctzll(v);
                        if(y && (!rest || rest==bit(y)) &&
                           ((others[j]|bit(x))&bit(y^end[j])) &&
                           ((others[i]|bit(y))&bit(x^end[i])))return true;
                    }
                }
            }
        }
        return false;
    }
    bool excludes(int budget) const {return budget==changed+2 && !possible();}
};
