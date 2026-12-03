// Exhaustive graph search. Bit i represents the truth value of DIMACS variable i+1.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
constexpr int n = 20, states = 1 << n;
struct Clause { int variables, negative; };
struct Reach { vector<int> parent; };

Reach explore(const vector<unsigned char>& energy, const vector<int>& critical, int cap, bool focused) {
    Reach result{vector<int>(states, -1)};
    vector<int> queue;
    for (int s=0; s<states; ++s) if (!energy[s]) {
        result.parent[s]=s;
        queue.push_back(s);
    }
    for (size_t i=0; i<queue.size(); ++i) {
        int next=queue[i];
        // A flipped bit repairs a false clause of the predecessor exactly when
        // it is the sole satisfying literal of a clause in this successor.
        int bits=focused ? critical[next] : states-1;
        while (bits) {
            int bit=bits & -bits;
            bits-=bit;
            int prev=next ^ bit;
            if (energy[prev] <= cap && result.parent[prev] == -1) {
                result.parent[prev]=next;
                queue.push_back(prev);
            }
        }
    }
    return result;
}
int main(int argc,char**argv) {
    if (argc!=2) return 1;
    ifstream file(argv[1]);
    vector<Clause> clauses;
    string line;
    while(getline(file,line)) {
        if(line.empty() || line[0]=='c' || line[0]=='p' || line[0]=='%') continue;
        istringstream stream(line);
        int a,b,c,end;
        if(!(stream>>a>>b>>c>>end)) continue;
        if(end!=0) return 2;
        Clause k{0,0};
        for(int x:{a,b,c}) {
            if(!x || abs(x)>n) return 3;
            int bit=1<<(abs(x)-1);
            k.variables |= bit;
            if(x<0) k.negative |= bit;
        }
        if(__builtin_popcount((unsigned)k.variables)!=3) return 4;
        clauses.push_back(k);
    }
    if(clauses.size()!=91) return 5;
    vector<unsigned char> energy(states);
    vector<int> critical(states);
    for(int s=0;s<states;++s) {
        int count=0, mask=0;
        for(auto k:clauses) {
            int truebits=(s ^ k.negative) & k.variables;
            count += truebits==0;
            if(!(truebits & (truebits-1))) mask |= truebits;
        }
        energy[s]=count;
        critical[s]=mask;
    }
    cout<<"size "<<count(energy.begin(),energy.end(),0)<<" "<<count(energy.begin(),energy.end(),1)<<"\n";
    for(int cap=1;cap<=4;++cap) {
        auto all=explore(energy,critical,cap,false);
        auto focus=explore(energy,critical,cap,true);
        int a=0,f=0,first=-1;
        for(int s=0;s<states;++s) if(energy[s]==1) {
            bool reached=all.parent[s]>=0, repaired=focus.parent[s]>=0;
            if(repaired && !reached) return 6;
            a+=reached; f+=repaired;
            if(reached && !repaired && first<0) first=s;
        }
        cout<<"cap "<<cap<<" "<<a<<" "<<f<<"\n";
        if(first>=0) {
            cout<<"witness "<<cap;
            for(int s=first;;s=all.parent[s]) {
                cout<<" "<<s;
                if(!energy[s]) break;
            }
            cout<<"\n";
        }
    }
}
