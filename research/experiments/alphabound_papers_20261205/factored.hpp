template<int N> bool admits_two_fast(const TwoWrites<N>& h){
    using H=TwoWrites<N>;
    Map need[N],pair_need[N][N];
    if(!h.required(-1))return true;
    for(int i=0;i<N;i++){
        need[i]=h.required(i);
        for(int j=0;j<N;j++)if(i!=j)pair_need[i][j]=h.required(i,j);
    }
    for(int i=0;i<N;i++){
        for(Map u=h.others[i];u;u&=u-1){
            int x=(1<<i)^__builtin_ctzll(u);
            if(!x)continue;
            Map xb=H::bit(x),rest=need[i]&~xb;
            if(!rest && (h.others[i]&H::bit(x^h.end[i])))return true;
            if(!h.diff[i])continue;
            if(rest && !(rest&(rest-1))){
                int y=__builtin_ctzll(rest);
                if((h.others[i]&H::bit(y^h.end[i])) && (h.others[i]&H::bit(x^y)))return true;
            }else if(!rest){
                for(Map v=h.others[i];v;v&=v-1){
                    int y=h.end[i]^__builtin_ctzll(v);
                    if(y && (h.others[i]&H::bit(x^y)))return true;
                }
            }
            for(int j=0;j<N;j++)if(i!=j && h.diff[j]){
                Map needed=pair_need[i][j]&~xb;
                Map possible=h.others[j]|xb;
                auto fits=[&](int y){
                    return y && (possible&H::bit(y^h.end[j])) &&
                        ((h.others[i]|H::bit(y))&H::bit(x^h.end[i]));
                };
                if(needed){
                    if(needed&(needed-1))continue;
                    int y=__builtin_ctzll(needed);
                    if((possible&H::bit(y^(1<<j))) && fits(y))return true;
                }else{
                    for(Map v=possible;v;v&=v-1)
                        if(fits((1<<j)^__builtin_ctzll(v)))return true;
                }
            }
        }
    }
    return false;
}
