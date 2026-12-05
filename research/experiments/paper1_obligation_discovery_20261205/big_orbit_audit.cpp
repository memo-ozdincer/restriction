#include "orbit_projected.hpp"
#include "symmetric_projected.hpp"
#include <iostream>
template<int N,int K> void run(){
 auto st=std::chrono::steady_clock::now();SymmetricPDB<N,K>a;
 OrbitPDB<N,K>b;long long mismatch=0;assert(a.queue.size()==b.queue.size());
 for(uint32_t id:a.queue){
   uint64_t x=uint64_t(a.heads[id/a.tailcount])|(uint64_t(a.tails[id%a.tailcount])<<(K*K));
   if(a.dist[id]!=b.get(x))mismatch++;
 }
 std::cout<<"{\"n\":"<<N<<",\"k\":"<<K<<",\"states\":"<<a.queue.size()<<",\"mismatch\":"<<mismatch<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-st).count()<<"}"<<std::endl;
 assert(!mismatch);
}
int main(){run<7,4>();run<8,4>();}
