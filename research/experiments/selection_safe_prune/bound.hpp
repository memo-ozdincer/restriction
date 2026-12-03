template<int N> int directional_bound(Map m,bool hard){
  uint64_t available=0,needed=0;
  int changed=0;
  for(int i=0;i<N;i++) {
    int initial=1<<i,final=(m>>(6*i))&63;
    if(initial!=final){++changed;needed|=1ULL<<(initial^final);}
    if(hard)available|=(1ULL<<initial)|(1ULL<<final);
  }
  return changed+(hard?(__builtin_popcountll(needed&~available)+1)/2:0);
}
template<int N> Map transpose_map(Map m){
  Map result=0;
  for(int i=0;i<N;++i)for(int j=0;j<N;++j)
    result|=((m>>(6*i+j))&1ULL)<<(6*j+i);
  return result;
}
template<int N> int bound(Map m,bool hard){
  return std::max(directional_bound<N>(m,hard),directional_bound<N>(transpose_map<N>(m),hard));
}
