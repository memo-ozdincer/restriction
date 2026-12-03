"""Build a one-action fork of the authors' SC13 probSAT three-SAT kernel."""
from pathlib import Path
import hashlib
import sys

src=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(src).hexdigest()=='ef6e1e562e5fee823079c495a2867d4baf763ed2cad79e2a2ed959af77399681'
s=src.decode()
preamble=r'''
static int arm, fired, nativeMove, chosenMove, neutralCount, unlockCount;
static int lookChecks, actualSeed, post[64], npost;
static char forkAssignment[251];
static unsigned int auxiliary;
static int pickAux(int n) {
    // Separate random stream so replacing one move never consumes a native draw.
    unsigned int threshold = (0u-(unsigned)n) % (unsigned)n;
    do { auxiliary = auxiliary*1664525u+1013904223u; } while (auxiliary<threshold);
    return auxiliary%(unsigned)n;
}
static int broken(int var) {
    int lit=atom[var] ? var : -var, c;
    for(int j=0; (c=occurrence[numVars+lit][j]); ++j)
        if(numTrueLit[c]==1) return 1;
    return 0;
}
static int becomesSafe(int var,int perturb) {
    int lit=atom[var] ? var : -var, c;
    for(int j=0; (c=occurrence[numVars+lit][j]); ++j) {
        int truths=numTrueLit[c];
        for(int z=0;clause[c][z];++z) {
            int l=clause[c][z];
            if(abs(l)==perturb) truths += (atom[perturb]==(l>0)) ? -1 : 1;
        }
        if(truths==1) return 0;
    }
    return 1;
}
static int departure(int bestVar,int rClause) {
    if(fired<0 && numFalse==1) {
        int *cl=clause[rClause], direct=0;
        for(int j=0;cl[j];++j) if(!broken(abs(cl[j]))) direct=1;
        if(!direct) {
            fired=(int)flip;
            nativeMove=bestVar;
            for(int v=1;v<=numVars;++v) forkAssignment[v-1]='0'+atom[v];
            forkAssignment[numVars]=0;
            int neutral[251], first=0;
            for(int v=1;v<=numVars;++v) {
                int focused=0;
                for(int j=0;cl[j];++j) if(abs(cl[j])==v) focused=1;
                if(focused || broken(v)) continue;
                neutral[neutralCount++]=v;
                int unlocks=0;
                for(int j=0;cl[j];++j) {
                    ++lookChecks;
                    if(becomesSafe(abs(cl[j]),v)) {unlocks=1;break;}
                }
                if(unlocks) { if(!first) first=v; ++unlockCount; }
            }
            if(arm==1) bestVar=1+pickAux(numVars);
            if(arm==2 && neutralCount) bestVar=neutral[pickAux(neutralCount)];
            if(arm==3 && first) bestVar=first;
            chosenMove=bestVar;
        }
    }
    if(fired>=0 && npost<64) post[npost++]=bestVar;
    return bestVar;
}
'''
s=s.replace('static inline void pickAndFlipNC()',preamble+'\nstatic inline void pickAndFlipNC()',1)
target='bestVar = abs(clause[rClause][i]);'
assert target in s
s=s.replace(target,target+'\n bestVar=departure(bestVar,rClause);',1)
s=s[:s.index('int main(int argc, char *argv[])')] + r'''
int main(int argc,char **argv) {
    parseParameters(argc,argv); parseFile(); setupParameters(); initLookUpTable();
    if(numVars!=250 || maxClauseSize!=3 || pickAndFlipVar!=pickAndFlipNC) return 2;
    arm=atoi(getenv("DEPARTURE_ARM"));
    int nseeds=atoi(getenv("DEPARTURE_SEEDS"));
    int firstSeed=seed;
    for(int k=0;k<nseeds;++k) {
        fired=-1; nativeMove=chosenMove=neutralCount=unlockCount=lookChecks=npost=0;
        forkAssignment[0]='-'; forkAssignment[1]=0;
        actualSeed=firstSeed+k;
        auxiliary=(unsigned)actualSeed ^ 0x3f12ca9dU;
        srand(actualSeed); init(); bestNumFalse=numClauses;
        for(flip=0; flip<maxFlips && numFalse; ++flip) {
            pickAndFlipVar();
            printStatsEndFlip();
        }
        if(!numFalse && !checkAssignment()) return 3;
        printf("RESULT %d %d %lld %d %d %d %d %d %d %d %d %s ",
               actualSeed,arm,flip,numFalse,bestNumFalse,fired,nativeMove,chosenMove,
               neutralCount,unlockCount,lookChecks,forkAssignment);
        for(int v=1; v<=numVars;++v) putchar('0'+atom[v]);
        printf(" ");
        for(int i=0;i<npost;++i) printf("%s%d",i?",":"",post[i]);
        printf("\n");
    }
    return 0;
}
'''
Path(sys.argv[2]).write_text(s)
