#include <algorithm>
extern "C" int steepest_scan(int n, const double* d, int* t) {
    double largest = 1e-12;
    int begin=-1, end=-1;
    for (int i=0; i<n-2; ++i) {
        int a=t[i], b=t[i+1];
        for (int j=i+2; j<n-(i==0); ++j) {
            int c=t[j], e=t[(j+1)%n];
            double delta=d[a*n+b]+d[c*n+e]-d[a*n+c]-d[b*n+e];
            if (delta>largest) {largest=delta; begin=i+1;end=j;}
        }
    }
    if (begin<0) return 0;
    std::reverse(t+begin,t+end+1);
    return 1;
}
