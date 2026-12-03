#define main original_experiment_main
#include "../../alchemy_compression/run.cpp"
#undef main

// Commuting trace reduction. The current gate cancels the nearest identical
// gate when every intervening gate commutes with it.
Word cancel(const Word& w) {
    Word rest;
    for (auto g:w) {
        bool erased=false;
        for (int j=int(rest.size())-1;j>=0;--j) {
            auto other=rest[j];
            if (other==g) {
                rest.erase(rest.begin()+j);erased=true;break;
            }
            if (src[g]==dst[other] || dst[g]==src[other]) break;
        }
        if (!erased) rest.push_back(g);
    }
    assert(matrix(rest)==matrix(w));
    return rest;
}

int main(int argc,char** argv) {
    assert(argc==3);
    init();
    // Exact expected positive shortening for one raw proposal per state.
    // All compared candidates have equal final length, so common #windows drops out.
    std::vector<double> gains(words.size());
    for (size_t i=1;i<words.size();i++) {
        for (auto alt:alternatives[i])
            gains[i]+=std::max(0,int(words[i].size())-int(words[alt].size()));
        if (!alternatives[i].empty()) gains[i]/=alternatives[i].size();
    }
    std::ifstream data(argv[1]);
    std::ofstream out(argv[2]);
    int n,root_id=0;
    uint64_t valuations=0;
    while(data>>n) {
        Word root(n);
        for(auto& g:root)data>>g;
        for(int rep=0;rep<8;rep++) for(int arm=0;arm<2;arm++) {
            RNG rng(99177601ULL+9973ULL*root_id+113ULL*rep);
            Word w=root;
            out<<"{\"id\":"<<root_id<<",\"rep\":"<<rep
               <<",\"arm\":\""<<(arm?"commuting":"mass")<<"\",\"direct_cancel\":"<<cancel(root).size()<<",\"edits\":[";
            for(int t=0;t<H;t++) {
                std::array<Edit,Q+1> cand{};
                int best_delta=0;
                for(int a=0;a<Q;a++){
                    cand[a]=propose(w,rng);
                    best_delta=std::min(best_delta,delta(cand[a]));
                }
                std::vector<Edit> tie;
                std::pair<int,long long> best={-100,-1};
                for (auto& e:cand) {
                    if(noop(e) || delta(e)!=best_delta)continue;
                    Word next=w;
                    apply_edit(next,e);
                    double m=0;
                    for(int l=1;l<=3;l++)
                        for(int k=0;k+l<=int(next.size());k++)
                            m+=gains[wordid(next,k,l)];
                    auto score=std::make_pair(arm?-int(cancel(next).size()):0,std::llround(1e7*m));
                    ++valuations;
                    if(score>best) {tie.clear();best=score;}
                    if(score==best)tie.push_back(e);
                }
                if(tie.empty())tie.push_back({});
                auto e=tie[std::min(int(uniform(rng)*tie.size()),int(tie.size()-1))];
                if(t)out<<",";
                out<<"["<<e.pos<<","<<e.in<<",";
                wordjson(out,words[e.out]);out<<"]";
                apply_edit(w,e);
            }
            assert(permutation(w)==permutation(root));
            out<<"],\"end\":";wordjson(out,w);out<<"}\n";
        }
        root_id++;
    }
    assert(root_id==128);
    std::cout<<valuations<<" candidate valuations\n";
}
