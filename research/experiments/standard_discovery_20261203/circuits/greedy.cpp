#define main archive_main
#include "../../alchemy_compression/run.cpp"
#undef main
bool can_shorten(Word const&w,long long&checks){
    for(int n=1;n<=3;n++)for(int i=0;i+n<=int(w.size());i++){checks++;int id=wordid(w,i,n);for(int alt:alternatives[id])if(int(words[alt].size())<n)return true;}return false;
}
int main(int argc,char**argv){
    assert(argc==4);init();Policy p(42);std::ifstream weights(argv[1]);for(auto &v:p.w)weights>>v;assert(weights);std::ifstream data(argv[2]);std::ofstream f(argv[3]);std::vector<Word>roots;int n;while(data>>n){Word w(n);for(auto&v:w)data>>v;roots.push_back(w);}assert(roots.size()==128);std::vector<std::string>labels={"native","greedy","learned_tie","lookahead"};
    std::array<long long,4>total{},look{};
    for(int j=0;j<128;j++)for(int rep=0;rep<8;rep++)for(int arm=0;arm<4;arm++){
        RNG r(81233000ULL+9973ULL*j+113ULL*rep);auto const&root=roots[j];Word w=root;
        f<<"{\"id\":"<<j<<",\"rep\":"<<rep<<",\"arm\":\""<<labels[arm]<<"\",\"edits\":[";
        if(arm==0){Episode e=rollout(w,p,r,0,1.,false);w=e.end;for(int t=0;t<H;t++){if(t)f<<",";auto a=e.edits[t];f<<"["<<a.pos<<","<<a.in<<",";wordjson(f,words[a.out]);f<<"]";}}
        else for(int t=0;t<H;t++){
            std::array<Edit,Q+1> cand{};for(int k=0;k<Q;k++)cand[k]=propose(w,r);int best=0;for(auto const&e:cand)best=std::min(best,delta(e));std::vector<int>tie;for(int k=0;k<=Q;k++)if(delta(cand[k])==best)tie.push_back(k);
            if(arm==3&&best==0){std::vector<int>u;for(int k:tie)if(!noop(cand[k])){Word v=w;apply_edit(v,cand[k]);if(can_shorten(v,look[arm]))u.push_back(k);}if(!u.empty())tie=u;}
            int k;
            if(arm==2){std::vector<double>score;double mx=-1e100;for(int k:tie){double s=0;for(int z:feats(w,cand[k]))s+=p.w[z];score.push_back(s);mx=std::max(mx,s);}double sum=0;for(double&v:score){v=std::exp(v-mx);sum+=v;}double u=uniform(r)*sum;k=tie.back();for(int i=0;i<int(tie.size());i++){u-=score[i];if(u<0){k=tie[i];break;}}}
            else k=tie[randint(r,tie.size())];auto e=cand[k];if(t)f<<",";f<<"["<<e.pos<<","<<e.in<<",";wordjson(f,words[e.out]);f<<"]";apply_edit(w,e);
        }
        assert(matrix(w)==matrix(root));total[arm]+=w.size();f<<"],\"end\":";wordjson(f,w);f<<"}\n";
    }
    for(int arm=0;arm<4;arm++)std::cout<<labels[arm]<<" "<<double(total[arm])/1024<<" extra_lookahead_window_checks "<<look[arm]<<"\n";
}
