from pathlib import Path
import sys

here=Path(__file__).resolve().parent
old=here.parent/'alphabound_temporal_20261205'
sys.path.insert(0,str(old))
from repair import benchmark,runner,replace_once,addition,arms

# Load the previously published mode-14 source block without launching its benchmark.
import ast
tree=ast.parse((old/'saturation_repair.py').read_text())
node=next(v for v in tree.body if isinstance(v,ast.Assign) and v.targets[0].id=='modes')
pair_modes=eval(compile(ast.Expression(node.value),str(old),'eval'),{'arms':arms})
modes='''
 if(mode==15 || mode==16){
     if(prune_budget(m,budget,14,st))return true;
     if(mode==15){
         auto reject=[&](Map x){
             return directional_bound<6>(x,false)+2==budget && !TwoWrites<6>(x).possible();
         };
         return reject(m)||reject(transpose_map<6>(m));
     }
     if(budget<=4 || !prune_budget(m,budget-1,14,st))return false;
     for(int c=0;c<6;c++)for(int t=0;t<6;t++)if(c!=t){
         ++backup_probes;
         if(!prune_budget(apply(m,c,t),budget-1,14,st))return false;
     }
     return true;
 }
'''+pair_modes
program=replace_once(runner,'[9,10,11,11,10,9]','[14,14,15,16,16,15,14]')
if '--factored' in sys.argv:
    addition+='\n#include "'+str(here/'two.hpp')+'"\n#include "'+str(here/'factored.hpp')+'"\nstd::unordered_map<Map,bool> feasibility_cache;\n'
    program=program.replace('[14,14,15,16,16,15,14]','[14,14,15,17,17,15,14]')
    program=replace_once(program,'backup_probes=0; lmc_cache.clear();','backup_probes=0; lmc_cache.clear(); feasibility_cache.clear();')
    modes="""
 if(mode==17){
     if(prune_budget(m,budget,14,st))return true;
     if(budget<=4)return false;
     auto reject=[&](Map x){
         if(directional_bound<6>(x,false)+2!=budget)return false;
         auto hit=feasibility_cache.find(x);
         if(hit!=feasibility_cache.end())return hit->second;
         bool excluded=!admits_two_fast(TwoWrites<6>(x));
         feasibility_cache.emplace(x,excluded);
         return excluded;
     };
     return reject(m)||reject(transpose_map<6>(m));
 }
"""+modes
benchmark(program,addition+'\n#include "saturation.hpp"\n#include "'+str(here/'two.hpp')+'"\n',modes)
