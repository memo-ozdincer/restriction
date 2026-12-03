# Exact learned finite operator, arbitrary-length external token composition
Actual published Kohli 28,519,680-parameter looped Transformer, pinned
checkpoint epoch5019 and source (same as parent frozen pilot); native
one-hop input entity+relation, official 50-token padding and full
vocabulary output. Audited all2000 possible (200 entities ×10 relations)
using actual released weights on local MPS Torch2.8 FP32. These are
atomic facts available in original training, not unseen primitive
facts. No training, no cluster job.

| Fixed recurrent loop count | Actual full-vocab correct /2000 | Minimum logit margin vs runner-up |
|---|---:|---:|
|1|2000|4.8546|
|2|2000|11.8501|
|3|2000|9.4300|
|4|2000|8.0212|
|5|2000|6.1395|
|6|2000|4.5259|
|7|2000|3.2857|
|8|2000|2.3221|

No argmax ties. Globally choose 1 fixed loop, all exact (not per-row
oracle). Independently replay64 predeclared entries in differently
grouped batch7, last batch1; no changed output. Whole exhaustive table
from actual model outputs, not target labels. Certificate.json recomputed
independently from original source atomic records and raw model outputs.

Conditional finite-algebra proof: let learned table L(e,r) be the
actual globally depth1 model token output and T(e,r) the independently
verified canonical relation mapping. Exhaustive L=T on every legal
(e,r). For any finite operation sequence r1,...,rk and initial legal e,
induction gives the identical next entity on every step when the
model's own previous token becomes the next entity. Every legal entity
remains in the finite domain. Thus fixed-interface **memoized learned
operator** executes arbitrary-length compositions exactly; not a proof
of backend-independent raw floating-point behavior or native autonomous
reasoning. This bypasses the recurrent state's context/history
incompatibility found in previous frozen pilot by ordinary symbolic
token interface. It is not a new algorithm.

| Independent fresh random streams | Whole streams exact | Verified every-step outputs |
|---|---:|---:|
|128 operations|64/64|8,192|
|1024 operations|64/64|65,536|

All73,728 explicit table lookups use model-owned previous output only;
no true target midpoint supplied to next lookup. Raw full actual and
oracle paths agree at every position; sequences generated before
model evaluation and far exceed released training max40 hops. Actual
native architecture has fixed50-token context, so this is external
streaming interface not a native full-context 1024-hop result.

Compute: 2000 unique rows plus48 padding (32 batch64), each8 recurrent
stack calls =16,384 calls /3,276,800 padded token-layer calls, plus64
one-loop alternate-shape rows =64 calls /12,800 token-layer calls.
Actual qualified fixed-depth memoized table reused73,728 lookups; no
extra model inference while executing them. Uncached hypothetical
one-loop model calls73,728 /14,745,600 padded token-layer calls
(only diagnostic cost; not actually run). Local wall105.89s includes
full sweep, checkpoint/data and verification. Classical exact table
lookups are identically effective and much cheaper; no speed/novelty
claim. Retain exact separation primitive competence vs native orchestration,
not an intervention or a learned generalized solver. This is stronger
finite factual certification than merely successful long examples.

Raw2k model predictions/margins at every fixed depth, all stream
paths, hashes, source and independently recomputed certificate retained.
No gold intermediate labels or oracle selection in execution.
