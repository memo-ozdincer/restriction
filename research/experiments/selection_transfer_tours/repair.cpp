#include <algorithm>
extern "C" int descend(int n, const double* d, int* t) {
    int moves = 0;
    for (;;) {
        double gain = 1e-12;
        int from=-1, to=-1;
        for(int i=0;i<n-2;i++) {
            int a=t[i], b=t[i+1];
            for(int j=i+2;j<n-(i==0);j++) {
                int c=t[j], e=t[(j+1)%n];
                double delta=d[a*n+b]+d[c*n+e]-d[a*n+c]-d[b*n+e];
                if(delta>gain) { gain=delta; from=i+1; to=j; }
            }
        }
        if(from==-1) return moves;
        std::reverse(t+from,t+to+1);
        moves++;
    }
}
