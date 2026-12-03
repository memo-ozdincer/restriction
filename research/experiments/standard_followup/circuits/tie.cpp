// Frozen scorer ablations on exactly the same initial roots and RNG seeds.
#define main original_experiment_main
#include "../../alchemy_compression/run.cpp"
#undef main

int main(int argc, char** argv) {
    assert(argc == 4);
    init();
    std::ifstream weights(argv[1]), roots(argv[2]);
    std::ofstream out(argv[3]);
    Policy model(42);
    for (auto& param : model.w) weights >> param;
    assert(weights);
    int n, root_id = 0;
    const std::vector<std::string> arms = {
        "uniform", "length", "edit", "edit_left", "edit_right", "full", "shuffle"
    };
    while (roots >> n) {
        Word initial(n);
        for (auto& gate : initial) roots >> gate;
        for (int rep=0; rep<8; ++rep) {
            uint64_t seed = 99177601ULL + 9973ULL*root_id + 113ULL*rep;
            for (auto& arm : arms) {
                RNG rng(seed), shuffle_rng(seed+435641ULL);
                Word w = initial;
                out << "{\"id\":" << root_id << ",\"rep\":" << rep
                    << ",\"arm\":\"" << arm << "\",\"edits\":[";
                for (int t=0; t<H; ++t) {
                    std::array<Edit,Q+1> candidates{};
                    int best_delta=0;
                    for (int a=0; a<Q; ++a) {
                        candidates[a]=propose(w,rng);
                        best_delta=std::min(best_delta,delta(candidates[a]));
                    }
                    std::vector<Edit> tie;
                    for (auto& e:candidates)
                        if (delta(e)==best_delta && !noop(e)) tie.push_back(e);
                    if (tie.empty()) tie.push_back({});
                    std::vector<double> scores, contexts;
                    for (auto& e:tie) {
                        auto f=feats(w,e);
                        double length=model.w[f[0]]+model.w[f[5]];
                        double edit=length+model.w[f[1]];
                        double left=model.w[f[2]],right=model.w[f[3]],both=model.w[f[4]];
                        double s=edit;
                        if (arm=="uniform") s=0;
                        if (arm=="length") s=length;
                        if (arm=="edit_left") s+=left;
                        if (arm=="edit_right") s+=right;
                        scores.push_back(s);
                        contexts.push_back(left+right+both);
                    }
                    if (arm=="shuffle")
                        std::shuffle(contexts.begin(),contexts.end(),shuffle_rng);
                    if (arm=="full" || arm=="shuffle")
                        for (size_t i=0;i<tie.size();i++) scores[i]+=contexts[i];
                    double peak=*std::max_element(scores.begin(),scores.end());
                    double total=0;
                    for (auto& s:scores) total+=s=std::exp(s-peak);
                    double draw=uniform(rng)*total;
                    size_t chosen=0;
                    while (chosen+1<tie.size() && draw>=scores[chosen])
                        draw-=scores[chosen++];
                    auto e=tie[chosen];
                    if (t) out<<",";
                    out<<"["<<e.pos<<","<<e.in<<",";
                    wordjson(out,words[e.out]);out<<"]";
                    apply_edit(w,e);
                }
                assert(matrix(w)==matrix(initial));
                assert(permutation(w)==permutation(initial));
                out<<"],\"end\":";wordjson(out,w);out<<"}\n";
            }
        }
        ++root_id;
    }
    assert(root_id==128);
}
