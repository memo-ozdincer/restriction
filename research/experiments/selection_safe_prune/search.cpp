// The new search runs against the released experiment's exact five-wire table.
#define LOCAL_WIDTH 5
#define main historical_main
#include "../consequence_circuit/windows.cpp"
#undef main
#include <string>

struct Cache {
    array<vector<int>,64> subsets;
    explicit Cache(int n) {
        for (int a=0;a<64;++a) {
            if(a/8==a%8 || max(a/8,a%8)>=n)continue;
            for(int s=0;s<(1<<n);++s)
                if(__builtin_popcount((unsigned)s)==W && (mask(a)&s)==mask(a))
                    subsets[a].push_back(s);
        }
    }
};

Edit search(const GateList& seq,int mode,const Cache& cache,Stats& work) {
    Edit best;
    const int n=seq.size();
    vector<int> indices(n), states(n);
    array<int,8> local{};
    for(int first=0;first<n;++first)for(int s:cache.subsets[seq[first]]){
        array<int,W> global{};
        int length=0,width=0,used=0,blocked_c=0,blocked_t=0,m=identity;
        int seen_c=0,dup_c=0,seen_t=0,dup_t=0;
        auto accept=[&](int size,int map,int gain){
            int word=map;GateList replacement;
            auto wires=global;
            int spare=0;
            for(int v=0;v<8;++v) if(used&(1<<v))++spare;
            for(int v=0;spare<W && v<8;++v) if((s&(1<<v)) && !(used&(1<<v)))wires[spare++]=v;
            while(word!=identity){
                const int g=parent_gate[word];
                replacement.push_back(8*wires[g/8]+wires[g%8]);
                word=left_apply(word,g/8,g%8);
            }
            reverse(replacement.begin(),replacement.end());
            best={vector<int>(indices.begin(),indices.begin()+size),move(replacement),gain};
        };
        for(int k=first;k<n;++k){
            const int a=seq[k], c=a/8,t=a%8,cb=1<<c,tb=1<<t;
            if(((cb|tb)&s)!=(cb|tb) || (cb&blocked_t) || (tb&blocked_c)){
                blocked_c|=cb;blocked_t|=tb;continue;
            }
            if(!(used&cb)){global[width]=c;local[c]=width++;used|=cb;}
            if(!(used&tb)){global[width]=t;local[t]=width++;used|=tb;}
            m=left_apply(m,local[c],local[t]);
            states[length]=m;indices[length]=k;++length;
            if(mode==3){dup_c|=cb&seen_c;dup_t|=tb&seen_t;seen_c|=cb;seen_t|=tb;}
            if(mode==0 && length>=2){
                work.probes++;
                int gain=length-distances[m];if(gain>best.gain)accept(length,m,gain);
            }
        }
        if(mode==0 || length<2)continue;
        if(mode==3 && length-max(__builtin_popcount(unsigned(seen_c^dup_c)),
                                  __builtin_popcount(unsigned(seen_t^dup_t)))<=best.gain)continue;
        work.probes++;int gain=length-distances[m];
        if(gain<=best.gain)continue;
        int lo=2,hi=length;
        if(mode!=2){
            while(lo<hi){
                int mid=(lo+hi)/2;work.probes++;
                if(mid-distances[states[mid-1]]<gain)lo=mid+1;else hi=mid;
            }
        }else lo=length;
        // Reconstruct the first-use order of the actual winning prefix.
        // Later gates can introduce extra wires and change spare ancilla tie breaks.
        used=0;width=0;
        for(int k=0;k<lo;++k)for(int v:{seq[indices[k]]/8,seq[indices[k]]%8})
            if(!(used&(1<<v))){global[width++]=v;used|=1<<v;}
        accept(lo,states[lo-1],gain);
    }
    return best;
}

int main(){
    using clock=chrono::steady_clock;auto t0=clock::now();build_table();
    const Cache cache(8);
    cout<<"READY "<<chrono::duration<double>(clock::now()-t0).count()<<endl;
    int mode,len;
    while(cin>>mode>>len){
        GateList seq(len);for(auto& a:seq)cin>>a;Stats st;
        auto start=clock::now();
        if(mode==-1 || mode==-2){
            seq=optimize(seq,8,mode==-1,st,100000000);
        }else{
            while(true){
                ++st.passes;Edit edit=search(seq,mode,cache,st);
                if(!edit.gain)break;
                st.edits.push_back(edit);apply_edit(seq,edit);
            }
        }
        auto ns=chrono::duration_cast<chrono::nanoseconds>(clock::now()-start).count();
        cout<<"{\"ns\":"<<ns<<",\"probes\":"<<st.probes<<",\"passes\":"<<st.passes<<",\"seq\":";
        print_seq(seq);cout<<",\"edits\":[";
        for(size_t i=0;i<st.edits.size();++i){
            if(i)cout<<",";
            cout<<"[";print_seq(st.edits[i].picked);cout<<",";print_seq(st.edits[i].replacement);cout<<"]";
        }
        cout<<"]}"<<endl;
    }
}
