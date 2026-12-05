// Proved relaxation: B contains rows receiving extra writes (not their mandatory
// final write). Each changed B row consumes >=1 extra; each unchanged B row >=2.
// A single-write changed row consumes its exact endpoint difference as a control.
// Fix relative order of these single writes. B endpoints may be available at
// any time (relaxation). If no eligible endpoint is available, an adjacent B
// row must produce that control with an extra write. Count DISTINCT values;
// at most k such values can be produced by k extra writes. No assumption that
// these temporaries actually can be simultaneously produced or stored.
template<int N> int extra_bound(Map m,const std::array<unsigned,N>& adj,int cap=3){
 int f[N],v[N];unsigned changed=0;
 for(int i=0;i<N;i++){f[i]=(m>>(6*i))&63;v[i]=f[i]^(1<<i);if(v[i])changed|=1u<<i;}
 int r=__builtin_popcount(changed);
 for(int k=0;k<cap;k++){
  for(unsigned B=0;B<(1u<<N);B++){
   if(__builtin_popcount(B)+__builtin_popcount(B&~changed)>k)continue;
   unsigned S=changed&~B;
   // enumerate all orders, prune on number of temporaries.
   auto dfs=[&](auto&& self,unsigned done,uint64_t temp)->bool{
    if(done==S)return true;
    for(unsigned todo=S&~done;todo;todo&=todo-1){
     int i=__builtin_ctz(todo);bool available=false;
     for(unsigned src=adj[i];src;src&=src-1){
      int j=__builtin_ctz(src);
      if(B&(1u<<j)){if(v[i]==(1<<j)||v[i]==f[j])available=true;}
      else if(v[i]==((done&(1u<<j))?f[j]:(1<<j)))available=true;
     }
     uint64_t next=temp;
     if(!available){
      if(!(adj[i]&B))continue;
      next|=1ull<<v[i];
      if(__builtin_popcountll(next)>k)continue;
     }
     if(self(self,done|(1u<<i),next))return true;
    }
    return false;
   };
   if(dfs(dfs,0,0))return r+k;
  }
 }
 return r+cap;
}
template<int N> Map inverse_map(Map m){
 unsigned a[N],b[N];for(int i=0;i<N;i++){a[i]=(m>>(6*i))&63;b[i]=1u<<i;}
 for(int i=0;i<N;i++){int j=i;while(j<N&&!(a[j]&(1u<<i)))j++;assert(j<N);std::swap(a[i],a[j]);std::swap(b[i],b[j]);for(int j=0;j<N;j++)if(j!=i&&(a[j]&(1u<<i))){a[j]^=a[i];b[j]^=b[i];}}
 Map out=0;for(int i=0;i<N;i++)out|=Map(b[i])<<(6*i);return out;
}
