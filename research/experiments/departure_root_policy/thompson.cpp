// Reuse the identical episode simulator for the adaptive search rival.
#define main original_driver
#include "run.cpp"
#undef main
int main(int argc,char **argv){
    if(argc!=2) return 1;
    int seed=std::stoi(argv[1]);
    Graph g{};
    for(int a=0;a<1024;a++)for(int b=0;b<1024;b++)
        if(__builtin_popcount(a^b)>=4)g[a][b/64]|=uint64_t(1)<<(b%64);
    std::array<int,160> hits{},tries{};
    std::mt19937 choose(50123+seed);
    std::string suffix=std::to_string(seed)+".txt";
    std::ofstream tr("ts-train"+suffix),te("ts-test"+suffix);
    for(int i=0;i<10240;i++){
        double best=-1;
        int arm=0;
        for(int a=0;a<160;a++){
            double x=std::gamma_distribution<double>(1+hits[a])(choose);
            double y=std::gamma_distribution<double>(1+tries[a]-hits[a])(choose);
            double draw=x/(x+y);
            if(draw>best){best=draw;arm=a;}
        }
        int draw=1070000+seed*30000+i,scores=0;
        auto path=run(g,draw,arm/4+1,arm%4,scores);
        tries[arm]++;hits[arm]+=path.size()==40;
        tr<<i<<" "<<arm<<" "<<draw<<" "<<path.size()<<" "<<scores<<"\n";
    }
    int arm=0;
    for(int a=1;a<160;a++)
        if((1+hits[a])*(2+tries[arm])>(1+hits[arm])*(2+tries[a]))arm=a;
    for(int i=0;i<2048;i++){
        int scores=0,draw=2070000+seed*30000+i;
        auto path=run(g,draw,arm/4+1,arm%4,scores);
        te<<i<<" "<<arm<<" "<<draw<<" "<<scores;
        for(int w:path)te<<" "<<w;
        te<<"\n";
    }
    return 0;
}
