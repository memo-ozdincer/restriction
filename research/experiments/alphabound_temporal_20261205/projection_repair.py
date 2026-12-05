from repair import runner,replace_once,benchmark,addition,arms

includes=addition+'''
#include <cassert>
#include "projection.hpp"
Projection<6>& projected(){
    static Projection<6> table;
    return table;
}
'''
modes='''
 if(mode==12 || mode==13){
     if(prune_budget(m,budget,9,st))return true;
     return projected().exceeds(m,budget,mode==13,backup_probes)
         || projected().exceeds(transpose_map<6>(m),budget,mode==13,backup_probes);
 }
'''+arms
# count variable type matches uint64_t on both Darwin and Linux
includes=includes.replace('unsigned long long backup_probes','uint64_t backup_probes')
program=replace_once(runner,'[9,10,11,11,10,9]','[9,9,12,13,11,11,13,12,9]')
# Time one table construction explicitly in the native process before the solver starts.
program=replace_once(program,'with tempfile.TemporaryDirectory()',"""
src=replace_once(src,'int main(){','''int main(){
 auto init_start=std::chrono::steady_clock::now();
 auto &table=projected();
 std::cerr<<"projection_build_seconds "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-init_start).count()
          <<" states "<<table.states<<std::endl;
''')
with tempfile.TemporaryDirectory()""")
benchmark(program,includes,modes)
