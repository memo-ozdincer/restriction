int best_short(Word const&w,long long&checks){int best=0;for(int n=1;n<=3;n++)for(int i=0;i+n<=int(w.size());i++){checks++;for(int alt:alternatives[wordid(w,i,n)])best=std::min(best,int(words[alt].size())-n);}return best;}
int scalar(Word const&w,int x){for(int g:w)if((x>>src[g])&1)x^=1<<dst[g];return x;}
bool equal(Word const&a,Word const&b){for(int x=0;x<(1<<N);x++)if(scalar(a,x)!=scalar(b,x))return false;return true;}
bool oov(Word const&w,Edit e){if(noop(e))return false;int mask=0;auto use=[&](int g){mask|=(1<<src[g])|(1<<dst[g]);};for(int i=std::max(0,e.pos-2);i<std::min(int(w.size()),e.pos+e.in+2);i++)use(w[i]);for(int g:words[e.out])use(g);return __builtin_popcount(unsigned(mask))>4;}
int main(int argc,char**argv){assert(argc==3);init();Policy p(42);std::ifstream weight(argv[1]);for(auto&v:p.w)weight>>v;assert(weight);std::ofstream f(argv[2]);
std::set<uint64_t>seen;std::vector<Word>roots;RNG gen(20261203+N);while(roots.size()<64){Word w(24);for(int&a:w)a=randint(gen,G);if(seen.insert(matrix(w)).second)roots.push_back(w);}std::vector<std::string>names={"native","greedy","lengths","learned_tie","lookahead"};std::array<long long,5>total{},look{},oovcnt{},selected{};
for(int j=0;j<64;j++)for(int rep=0;rep<8;rep++)for(int arm=0;arm<5;arm++){
    auto const&root=roots[j];RNG r(81233000ULL+9973ULL*j+113ULL*rep);Word w=root;f<<"{\"width\":"<<N<<",\"id\":"<<j<<",\"rep\":"<<rep<<",\"arm\":\""<<names[arm]<<"\",\"root\":";wordjson(f,w);f<<",\"edits\":[";
    for(int t=0;t<H;t++){
        std::array<Edit,Q+1>cand{};for(int k=0;k<Q;k++)cand[k]=propose(w,r);int best=0;for(auto const&e:cand)best=std::min(best,delta(e));std::vector<int>tie;for(int k=0;k<=Q;k++)if(arm==0||delta(cand[k])==best)tie.push_back(k);
        if(arm!=0){std::vector<int>u;for(int k:tie)if(!noop(cand[k]))u.push_back(k);if(!u.empty())tie=u;}
        if(arm==4){int m=0;std::vector<int>u;for(int k:tie){Word v=w;apply_edit(v,cand[k]);int d=best_short(v,look[arm]);if(d<m){m=d;u.clear();}if(d==m)u.push_back(k);}tie=u;}
        int k;
        if(arm==0||arm==2||arm==3){std::vector<double>score;double mx=-1e100;for(int k:tie){double s=0;auto fv=feats(w,cand[k]);if(arm==2&&!noop(cand[k]))s=p.w[fv[0]]+p.w[fv[5]];else for(int z:fv)s+=p.w[z];score.push_back(s);mx=std::max(mx,s);}double sum=0;for(double&v:score){v=std::exp(v-mx);sum+=v;}double u=uniform(r)*sum;k=tie.back();for(int i=0;i<int(tie.size());i++){u-=score[i];if(u<0){k=tie[i];break;}}}
        else k=tie[randint(r,tie.size())];auto e=cand[k];if(!noop(e)){selected[arm]++;oovcnt[arm]+=oov(w,e);}if(t)f<<",";f<<"["<<e.pos<<","<<e.in<<",";wordjson(f,words[e.out]);f<<"]";
        Word old=w;apply_edit(w,e);assert(equal(old,w));
    }
    assert(matrix(root)==matrix(w)&&equal(root,w));total[arm]+=w.size();f<<"],\"end\":";wordjson(f,w);f<<"}\n";
}
for(int a=0;a<5;a++)std::cout<<N<<" "<<names[a]<<" "<<double(total[a])/512<<" windowchecks "<<look[a]<<" selected_oov "<<oovcnt[a]<<"/"<<selected[a]<<"\n";
}
