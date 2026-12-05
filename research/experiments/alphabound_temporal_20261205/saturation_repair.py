from repair import runner,replace_once,benchmark,addition,arms

modes='''
 if(mode==14){
     if(prune_budget(m,budget,9,st))return true;
     auto excludes=[&](Map x){
         int r=directional_bound<6>(x,false);
         return budget>=r+2 && 2*(budget-r)<=r && Saturation<6>(x).excludes(budget);
     };
     return excludes(m)||excludes(transpose_map<6>(m));
 }
'''+arms
program=replace_once(runner,'[9,10,11,11,10,9]','[9,9,14,14,9]')
benchmark(program,addition+'\n#include "saturation.hpp"\n',modes)
