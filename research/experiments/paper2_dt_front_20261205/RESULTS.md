# Program E — Deep Thinking front: exact directional wrong-boundary region and native completion lower bound

Frozen actual trained width64 Progressive Deep Thinking (80,448 parameters), source SHA256 as recorded in prior certificates. No model changes, training, or scheduler allocation. This is a mathematical *obstruction to premature completion*, not an arbitrary-length native success theorem. The previously proved tiled correct stationary region remains valid.

## 1. Exact conditional localized wrong right-halfline return

Let the exact real-valued network use all-zero input on a right-bounded infinite halfline (positions indexed by distance d=0,1,... from right zero-padding edge). Let b(t) be the exact homogeneous infinite-line recurrence with all-zero input; assume it remains in the previously certified infinity envelope of radius 1.6e-11 about exact dyadic b0 (the prior bulk certificate). The exact dyadic offset profile d* has support in the last 48 sites; all other offsets are zero. Define the **distance-weighted** envelope

    ||h(t) - b(t) - d*||_w = sup_{d>=0,channel i} (3/2)^d |h_i(d,t)-b_i(t)-d*_i(d)|.

For any h initially in the weighted ball of radius 1e-6, the original recurrence returns to that ball after every 4 ticks and remains inside the outer weighted envelope R=1e-5 at every intermediate tick, with no additive disturbance. At **both rightmost sites**, the all-zero correct class (class 0) loses strictly to class 1 forever within this envelope. This is a wrong greedy-output region, not merely the prior homogeneous exact tie. The right halfline is essential: far left arbitrary perturbations do not satisfy this localized error metric.

| Checked quantity | Bound |
|---|---:|
| Center offset support | 48 sites |
| Exact weighted nominal center residual | 1.17813e-12 |
| Maximum depth of all non-bulk masks/ambiguity selections | 3 |
| Weighted nominal 1-step norm upper | 7.721858 |
| Weighted nominal 4-step norm upper | 0.376307493 |
| **Matched ordinary nominal 4-step norm lower** | 17.37448028 |
| Starting/outer radii | 1e-6 / 1e-5 |
| Uniform weighted remainder bound (includes bulk uncertainty and ambiguity) | 1.320935e-8 |
| Worst intermediate weighted deviation | <=7.735067e-6 |
| 4-step weighted return deviation | <=5.496500e-7 |
| Minimum regular mask separation | >=9.64867e-6 |
| Wrong strict head margin, both last sites | >=0.00695616 |

The comparison uses the *same* learned recurrence and nominal masks in both norms; no coordinate-conditioned retraining or implementation change. A large ordinary norm does not refute existence of a better contraction metric. The nonlinear return proof includes residuals and ReLU ambiguity, not just nominal spectral estimates.

### Proof outline and finite verification

Only the fourth recurrent-layer preactivations whose exact dyadic center magnitude is <1e-8 are ambiguous and their nominal mask is zero. For all other masks, exact center signs plus conservative unweighted preactivation derivative norm bounds on the whole outer envelope establish sign consistency inductively through the recurrence. At layer five, incorporate the absolute ambiguous contribution before verifying its mask. At far left, nominal mask and ambiguity selections are identical to the homogeneous bulk; near the right edge all differing rows are represented by the finite tile and dilation of their dependency cones.

Write F_R for the exact right-halfline recurrence and F_H for its homogeneous analogue. In the difference coordinate d=h-b, the nominal map is affine. If z=d-d*, then

    z(t+1)=A_R z(t)+e(t)

in the weighted coordinate, where e combines (a) exact dyadic nominal center residual; (b) uniform b(t)-b0 effect bounded by 2*||A_R||_infty*(3/2)^(maskdepth+5)*rb, since the homogeneous derivative and right row-summed derivative agree outside the finite mask-and-padding cone; (c) explicit nonlinear omitted ReLU contributions. The latter use the decomposition Q_R(v_R-v_H)+(Q_R uniform-Q_H)v_H, for omitted-positive preactivation vectors v and final convolution/readout mask Q. Far from boundary, the fourth-layer preactivation difference is the same masked linear operator on h-b; its restricted weighted gain is tiny. Near boundary directly bound the omitted ReLU magnitudes and perturbations, and bound the finite support of the homogeneous-vs-right last-convolution effect. This avoids an invalid unbounded spatial weight on an additive homogeneous error.

The verifier establishes the exact weighted residual and exact head/mask centers using integer dyadic convolution with a homogeneous ghost at the artificial left side and actual zero right padding. The representative N=96 contains every sparse power row context for powers1..4 (dependency radius5k plus maskdepth3). Rows with artificial-left dependence are omitted when taking the final row maxima, while conservative matrix-product roundoff bounds include all representative rows. Matrix weights are scaled by (3/2)^(tap offset) in weighted coordinates; the rational 2/3 rounding and coefficient scaling are explicitly bounded by conservative gamma factors. Sparse matrix error recurrence and norm outward rounding follow earlier audited checker with exact rational propagation. The matched ordinary lower bound accounts for scalar row-sum roundoff and subtracts total induced-norm matrix error. Verification arithmetic is conditional on ordinary IEEE binary64 sparse multiply/add/FMA as stated in previous proof; it is not a claim of FP32 model execution.

For k<=4, verify ||A_R^k||_w r + eta*sum_{j<k}||A_R^j||_w <= R and final k4 <=r as exact rational inequalities. Head margin incorporates sum of two readout-logit errors, based on conservative exact norm bounds. Independent serialized replay checks frozen dyadic centers and masks without running proposal synthesis. The exact inequalities, full rational bounds, and replay are stored in weighted_replay.json and weighted_proof.json. Previous bulk theorem supplies b(t) staying within rb indefinitely after its native entry, but this conditional proof alone does **not** supply the localized native entry.

## 2. Finite-window front search: negative gate, not impossibility

The earlier width512 small-period template failed. Registered wider probe uses native all-zero width4096 and front windows of 101 sites centered on first nonpositive head margin, ticks128..1024. Long interval average front position progresses 2.41 sites/tick in this probe; margin frontier is nonmonotone and not identical to hidden front. A conservative right-padding causal isolation condition restricts the comparison to ticks128..545 (418 windows). Allow integer shift alignment within +/-3 site offset around observed front displacement and fit macro-period q1..128. Best held-out half-window max residual is ~0.851 (q6), vs proposed <=1e-4. Not a proof that no phase-varying or other template works.

Registered PCA follow-up on first256 aligned isolated windows, tested remaining162. Rank16 explains 99.872% train variance but held-out max coordinate residual 0.21585 (<=1e-3 gate fails); rank128 still 0.07731. Nearest training-template max/median heldout residual .62668/.08280. This is useful geometric evidence against simply treating high explained variance as a certifiable narrow envelope. Full two-front launch/travel/collision proof remains unresolved.

## 3. Native entry and finite exact wrong-output witnesses

A direct native halfline integer-lattice cone verifier computes exact dyadic-weight update with floor rounding, global Lipschitz/rounding bounds, and exact homogeneous state beyond the right-boundary cone. Strictly wrong signs at both rightmost positions independently verified at ticks64,128,256 with no disturbance. All-zero sign margin means class0 minus class1 logit, so negative proves actual incorrect greedy output.

| Tick | Second-last margin (center of rigorous interval) | Last margin | Conservative all-zero finite length scope |
|---:|---:|---:|---:|
| 64 | -0.027995846760 | -0.139877083883 | L>=329 |
| 128 | -0.027997883355 | -0.139887259427 | L>=649 |
| 256 | -0.027997883960 | -0.139887262449 | L>=1289 |

Both logit errors each <=5.836e-31 even at tick256 (integer lattice scale2^4043); use twice this bound for signed margin. Exact rational upper margin bounds in right_exact_summary.json; raw integer logs preserved. Native projection radius1, recurrence radius5 per tick, head radius3. The conservative finite-length condition L>=5t+9 guarantees no left-padding involvement in either output's causal cone, so the halfline witnesses transfer exactly without numerical extrapolation. This differs from earlier interior tie bound: argmax tie-breaking cannot hide these wrong outputs.

**Native-entry upgrade PASS.** The exact homogeneous grid at t128,160,192,224,256 first enters the previous certified r=1e-12 bulk ball at tick224 (distance <=4.505779e-13). With the very same tick224, the exact right-halfline cone at lattice scale 2^4673 certifies the **weighted** distance between native h(t)-b(t) and saved dyadic offset center d* is at most **1.240071e-12**, vastly below the required r=1e-6. The maximal bound applies at distance48, channel32. The computation covers every causally affected hidden site, includes sum of rigorous errors for separately rounded h and b, and weights each coordinate difference by exact integer numerator3^d and binary denominator2^d. Beyond the finite right-padding cone, h and b are exactly equal by locality, and d*=0, so there is no unverified infinite tail. Increase lattice precision by 5t+1 bits when bounding weighted rounding error (because (3/2)^d < 2^d), no nonrigorous numerical tail truncation. All integer recurrence bounds and inequalities checked in GMP with exact dyadic weights. The exact bound is serialized in right_entry_summary.json and raw integer log.

**Theorem (native directional lower bound).** For the frozen trained width64 Progressive Deep Thinking network on all-zero input with exact real arithmetic and no disturbances, the native right-halfline recurrence has strictly wrong greedy predictions at both rightmost sites at every tick t>=224. Proof: the exact native homogeneous and weighted right-offset entries establish the premises of Section1; 32-step bulk return and 4-step weighted localized return hold indefinitely, preserving wrong margins at every intermediate tick. For each finite L and tick t>=224 with L>=5t+9, the two rightmost outputs agree exactly with this halfline, since their causal cones cannot intersect left padding. Therefore for every L>=1129, no completion time guaranteeing all outputs correct forever can be <=floor((L-9)/5). This is a **strict greedy-error** lower bound, not merely an unresolved strict-margin/tie argument. It applies to original native recurrence, without a state intervention or retraining. For finite L the certificate does not apply after left causal arrival and does not rule out eventual correct computation; the prior tiled solved region is itself certified, and length161 enters it natively (Section4).

The weighted proof reveals a sharp geometric distinction: the same nominal 4-step ordinary infinity norm exceeds17.37 while the weighted counterpart is below.377 and supports the full nonlinear conditional persistence proof. Spatial weighting penalizes deviations farther from the right boundary. This demonstrates directional localized stability rather than universal attraction or a proof of asymptotic unweighted instability. The observed left-to-right computational wave motivates this geometry but its actual nonlinear arbitrary-speed transit, launch and collision across all lengths remain unresolved.

## Reproduction and inventory

Local Apple M1 CPU (initial E delegation permitted local as feasible; user later requested Trillium exclusively, so no new local launches after that message, existing near-complete exact entry finished), Python system3.14 with NumPy/SciPy for sparse certifier, torch in /tmp/saunshi-cpu-venv for frozen probes/export, GMP C++ local. Use commands in PLAN/ scripts. No remote compute used (SSH login reachable but noninteractive scheduler commands unavailable; no need to allocate). Source hashes in source.sha256; omitted bulk local artifacts and deterministic generated-input/binary checksums in local_artifacts.sha256. Raw windows.npz (19 MB) and generated input text duplicating source coefficients/lattice center remain local; retained compact candidate center, masks and exact proof artifacts suffice to replay. No Paper1 changes.

Reproduction, from this directory with source artifacts restored:
- numerical front diagnostics: `/tmp/saunshi-cpu-venv/bin/python front_probe.py`, `python3 registration.py`, `python3 phase_geometry.py`; numerical halfline: `/tmp/saunshi-cpu-venv/bin/python right_probe.py`, `/tmp/saunshi-cpu-venv/bin/python right_long.py`, `python3 right_metric.py`.
- exact weighted certificate replay (skip numerical proposal): `python3 weighted_proof.py --replay`.
- exact homogeneous entry grid: `/tmp/saunshi-cpu-venv/bin/python bulk_entry_grid.py`.
- exact right witness: `/tmp/saunshi-cpu-venv/bin/python right_export.py 256`, compile `c++ -O3 -I/opt/homebrew/include -L/opt/homebrew/lib right_exact.cpp -lgmpxx -lgmp -o right_exact`, then `./right_exact <right_input.txt`.
- exact right weighted native entry: `/tmp/saunshi-cpu-venv/bin/python right_entry_export.py 224`, analogous GMP build of right_entry.cpp, then `./right_entry <right_entry_input.txt`.
- length161 exact collision/entry: `/tmp/saunshi-cpu-venv/bin/python collision_export.py 128`, analogous build of collision_exact.cpp, then `./collision_exact <collision_input.txt`.
- Exact verifier input metadata includes SHA256 of generated text; don't trust a different input artifact. Mac library paths may differ on Trillium; use uv for Python as requested.
- Verify tracked file hashes with `sha256sum -c SHA256SUMS`; preserve historical source paths.

## 4. Exact finite native completion on length161

The first width admissible to the prior arbitrary-length tiled region theorem now has exact native entry: all-zero L=161, native input projection and 128 unchanged recurrent updates, no pre-entry disturbance. Exact 2^2077 integer-lattice calculation bounds the infinity distance to the *same* saved dyadic tiled center by **1.0448963211498757e-11 < 1e-8**. Consequently the original trained network is strictly correct forever on this input from tick128, including every future independent coordinatewise additive disturbance of magnitude at most 1e-10 (from the previous tiled theorem). This is an exact end-to-end native result at one substantially larger width than the prior four length8 certificates, and a finite calibration of the transition across the entire domain. It is **not an arbitrary-L native entry theorem** and gives no general mixed-input claim.

The exact recurrence uses integer floor roundoff per convolution, binary floating source coefficients as exact dyadics, and ReLU/residual arithmetic exactly on the lattice. Verified convolution norm ceilings give recurrence Lipschitz bound A=42048 and total one-step rounding bound B=5256 lattice units. With E0=1 for input projection, E_{t+1}=A E_t+B. These bounds follow simple composition of the five convolutions and two residual blocks. All integer array entries incl weights use GMP arbitrary-size integers; no double error assumption is needed for this finite native proof. Exact center represented by the same lattice (dyadic denominators divide 2^2077). Output rational distance and strict inequality are in collision_exact.log; input metadata including exact coefficient norms and source hash in collision_metadata.json. Candidate numerical distance at128=1.04490e-11, min margin5.23578; checker uses original exact-real recurrence, not the numerical trajectory. Post-entry theorem has its previously stated sparse matrix rounding assumptions.
