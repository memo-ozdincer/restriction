#include "projected.hpp"
#include "symmetric_projected.hpp"
#include <iostream>
#include <chrono>
template<int N,int K> void run(){
 auto start=std::chrono::steady_clock::now();SymmetricPDB<N,K>s;
 double st=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 start=std::chrono::steady_clock::now();PDB<N,K>d;uint64_t mismatch=0;
 for(auto v:d.queue)if(s.get(v)!=d.dist[v])mismatch++;
 std::cout<<"{\"n\":"<<N<<",\"k\":"<<K<<",\"full_valid\":"<<d.queue.size()<<",\"orbit_valid\":"<<s.queue.size()<<",\"compressed_slots\":"<<s.dist.size()<<",\"uncompressed_slots\":"<<d.dist.size()<<",\"orbit_seconds\":"<<st<<",\"full_seconds_inc_replay\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"mismatch\":"<<mismatch<<"}"<<std::endl;
 assert(!mismatch);
}
int main(){run<4,3>();run<5,4>();run<6,4>();}
