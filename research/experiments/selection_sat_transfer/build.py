"""Instrument snapshots and substitute published NLocalSAT's initialization only."""
from pathlib import Path
import hashlib,subprocess,sys

source=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(source).hexdigest()=='ef6e1e562e5fee823079c495a2867d4baf763ed2cad79e2a2ed959af77399681'
s=source.decode()
s=s.replace('static inline void init() {','static const char *prediction;\nstatic inline void init() {',1)
s=s.replace('atom[i] = rand() % 2;', '''atom[i] = prediction ? ((rand()%100 > 90) ^ (prediction[i-1]-'0')) : rand()%2;''',1)
s=s.replace('//flip bestvar', '''if(getenv("TRACE_SAT_LANE")) printf("TRACE %d\\n", bestVar);
    //flip bestvar''',1)
s=s[:s.index('int main(int argc, char *argv[])')] + r"""
int main(int argc,char **argv) {
    parseParameters(argc,argv); parseFile(); setupParameters(); initLookUpTable();
    if (numVars!=250 || maxClauseSize!=3 || pickAndFlipVar!=pickAndFlipNC) return 2;
    prediction=getenv("LEARNED_SAT_BITS");
    if(prediction && strlen(prediction)!=250) return 3;
    const int firstSeed=seed;
    for(int lane=0;lane<8;lane++) {
        srand(firstSeed+lane);init();
        int best=numFalse; int firstBest=0;
        char bestBits[251];bestBits[250]=0;
        for(int k=1;k<=numVars;k++) bestBits[k-1]='0'+atom[k];
        printf("PRE %d %d %s\n",lane,numFalse,bestBits);
        for(flip=0;flip<32768 && numFalse;) {
            pickAndFlipVar();flip++;
            if(numFalse<best) {
                best=numFalse;firstBest=flip;
                for(int k=1;k<=numVars;k++)bestBits[k-1]='0'+atom[k];
            }
            if((flip>=256 && !(flip&(flip-1))) || !numFalse) {
                printf("POINT %d %lld %d %d %d %s ",lane,flip,numFalse,best,firstBest,bestBits);
                for(int k=1;k<=numVars;k++)putchar('0'+atom[k]);
                putchar('\n');
            }
        }
        if(!numFalse && !checkAssignment())return 4;
    }
    return 0;
}
"""
dest=Path('/tmp/rrl-selection-nlsat/panel.c');dest.write_text(s)
subprocess.run(['cc','-O3',str(dest),'-lm','-o',str(dest.with_suffix(''))],check=True)
