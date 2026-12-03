// For each first 2-opt kick, use the historical row-major candidate order
// and take the first strict steepest improvement until local optimality.
#include <algorithm>
#include <iostream>
#include <vector>
int main() {
    int n;
    std::cin >> n;
    std::vector<int> d(n*n), root(n);
    for (int &v : d) std::cin >> v;
    for (int &v : root) std::cin >> v;
    for (int i=0; i<n; ++i) for (int j=i+2; j<n; ++j) {
        if (i==0 && j==n-1) continue;
        auto p=root;
        std::reverse(p.begin()+i+1, p.begin()+j+1);
        int cost=0;
        for (int k=0;k<n;++k) cost+=d[p[k]*n+p[(k+1)%n]];
        std::cout << i << ' ' << j << ' ' << cost;
        while (true) {
            int low=0, left=0, right=0;
            for (int a=0;a<n;++a) for (int b=a+2;b<n;++b) {
                if (a==0 && b==n-1) continue;
                int u=p[a],v=p[(a+1)%n],w=p[b],x=p[(b+1)%n];
                int diff=d[u*n+w]+d[v*n+x]-d[u*n+v]-d[w*n+x];
                if (diff < low) { low=diff; left=a; right=b; }
            }
            if (low==0) break;
            std::reverse(p.begin()+left+1, p.begin()+right+1);
            cost+=low;
            std::cout << ' ' << cost;
        }
        std::cout << '\n';
    }
}
