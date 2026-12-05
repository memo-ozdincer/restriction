// Relax a specified row history by retaining every value once it appears.
template<int N> struct Timeline {
    int initial[N], final[N], delta[N];
    int changed = 0;
    unsigned pending = 0;
    Map initial_set = 0, final_set = 0;

    explicit Timeline(Map matrix) {
        for (int i=0; i<N; ++i) {
            initial[i]=1<<i;
            final[i]=(matrix>>(6*i))&63;
            delta[i]=initial[i]^final[i];
            initial_set |= Map(1)<<initial[i];
            final_set |= Map(1)<<final[i];
            if (delta[i]) {
                ++changed;
                pending |= 1u<<i;
            }
        }
    }

    bool reachable(bool reverse, int host=-1, int temp=0) const {
        const int* from=reverse?final:initial;
        const int* to=reverse?initial:final;
        Map available=reverse?final_set:initial_set;
        unsigned left=pending;
        bool first_done=host<0;
        if (host>=0) left &= ~(1u<<host);
        while (left || !first_done) {
            unsigned before=left;
            if (!first_done && ((available>>(from[host]^temp))&1)) {
                available |= Map(1)<<temp;
                left |= 1u<<host;
                first_done=true;
                // The first host event alone is progress, even if no other event fires.
                continue;
            }
            for (unsigned scan=left;scan;scan&=scan-1) {
                int i=__builtin_ctz(scan);
                int need=i==host ? temp^to[i] : delta[i];
                if ((available>>need)&1) {
                    available |= Map(1)<<to[i];
                    left ^= 1u<<i;
                }
            }
            if (left==before) return false;
        }
        return true;
    }

    bool admits_zero() const {
        return reachable(false) && reachable(true);
    }

    bool admits_one() const {
        Map endpoints=initial_set|final_set;
        for (unsigned hosts=pending; hosts; hosts&=hosts-1) {
            int i=__builtin_ctz(hosts);
            Map controls=0,required=0;
            for (int j=0;j<N;++j) if (j!=i) {
                controls |= (Map(1)<<initial[j])|(Map(1)<<final[j]);
                if(delta[j]) required |= Map(1)<<delta[j];
            }
            required &= ~endpoints;
            if (required & (required-1)) continue;
            for (Map bits=controls;bits;bits&=bits-1) {
                int temp=initial[i]^__builtin_ctzll(bits);
                if (!temp || !(controls & (Map(1)<<(temp^final[i])))) continue;
                if (required && required!=(Map(1)<<temp)) continue;
                if (reachable(false,i,temp) && reachable(true,i,temp)) return true;
            }
        }
        return false;
    }

    bool excludes(int budget) const {
        if (budget<changed) return true;
        if (budget>changed+1 || admits_zero()) return false;
        return budget==changed || !admits_one();
    }
};
