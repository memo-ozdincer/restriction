#define main archive_main
#include "../../alchemy_compression/run.cpp"
#undef main
int can_shorten(Word const&w,long long&checks){
int best=0;
    for(int n=1;n<=3;n++)for(int i=0;i+n<=int(w.size());i++){checks++;int id=wordid(w,i,n);for(int alt:alternatives[id])best=std::min(best,int(words[alt].size())-n);}return best;
}
int main(int argc,char**argv){
    assert(argc==4);init();Policy p(42);std::ifstream weights(argv[1]);for(auto &v:p.w)weights>>v;assert(weights);std::ifstream data(argv[2]);std::ofstream f(argv[3]);std::vector<Word>roots;int n;while(data>>n){Word w(n);for(auto&v:w)data>>v;roots.push_back(w);}assert(roots.size()==128);std::vector<std::string>labels={"greedy_noop","long_window","learned_lengths","learned_tie_noop","lookahead_best"};
    std::array<long long,5>total{},look{};
    for(int j=0;j<128;j++)for(int rep=0;rep<8;rep++)for(int arm=0;arm<5;arm++){
        RNG r(81233000ULL+9973ULL*j+113ULL*rep);auto const&root=roots[j];Word w=root;
        f<<"{\"id\":"<<j<<",\"rep\":"<<rep<<",\"arm\":\""<<labels[arm]<<"\",\"edits\":[";
        for(int t=0;t<H;t++){
            std::array<Edit,Q+1> cand{};for(int k=0;k<Q;k++)cand[k]=propose(w,r);int best=0;for(auto const&e:cand)best=std::min(best,delta(e));std::vector<int>tie;for(int k=0;k<=Q;k++)if(delta(cand[k])==best)tie.push_back(k);
            if(arm==0||arm==1||arm==3||arm==4){std::vector<int>u;for(int k:tie)if(!noop(cand[k]))u.push_back(k);if(!u.empty())tie=u;}
            if(arm==1){int m=0;for(int k:tie)m=std::max(m,cand[k].in);std::vector<int>u;for(int k:tie)if(cand[k].in==m)u.push_back(k);tie=u;}
            if(arm==4){int m=0;std::vector<int>u;for(int k:tie){Word v=w;apply_edit(v,cand[k]);int d=can_shorten(v,look[arm]);if(d<m){m=d;u.clear();}if(d==m)u.push_back(k);}tie=u;}
            int k;
            if(arm==2||arm==3){std::vector<double>score;double mx=-1e100;for(int k:tie){double s=0;auto fv=feats(w,cand[k]);if(arm==2&&!noop(cand[k]))s=p.w[fv[0]]+p.w[fv[5]];else for(int z:fv)s+=p.w[z];score.push_back(s);mx=std::max(mx,s);}double sum=0;for(double&v:score){v=std::exp(v-mx);sum+=v;}double u=uniform(r)*sum;k=tie.back();for(int i=0;i<int(tie.size());i++){u-=score[i];if(u<0){k=tie[i];break;}}}
            else k=tie[randint(r,tie.size())];auto e=cand[k];if(t)f<<",";f<<"["<<e.pos<<","<<e.in<<",";wordjson(f,words[e.out]);f<<"]";apply_edit(w,e);
        }
        assert(matrix(w)==matrix(root));total[arm]+=w.size();f<<"],\"end\":";wordjson(f,w);f<<"}\n";
    }
    for(int arm=0;arm<5;arm++)std::cout<<labels[arm]<<" "<<double(total[arm])/1024<<" extra_lookahead_window_checks "<<look[arm]<<"\n";
}
