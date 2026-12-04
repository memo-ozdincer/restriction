from pathlib import Path
import json
P=Path(__file__).resolve().parent
a=json.load(open(P/'audit.json'));l=json.load(open(P/'LOCK.json'));s=json.load(open(P/'summary.json'))
lines=['# Prospective order-statistic schedule — no advance unless feasibility gate passes','',
'**Registered design:** empirical finite correlated portfolio calibration rather than an assumed iid distribution. 64 random GL8 calibration roots; three further disjoint 64-root heldout panels. Exact same frozen neural checkpoint/public PyZX and deterministic compiler. All selection decisions frozen in LOCK.json before any heldout schedule execution.',
'', '| Wall budget (s/64 roots) | Calibration schedule | Heldout mean | Actual panel seconds | All feasible? |','|---:|---|---:|---|---|']
for b in a['budgets']:
 for k,r in b['choices'].items():
  lines.append(f"| {b['budget']:.3f} | {k}: {r['schedule']} | {r['mean']:.3f} | "+'/'.join(f'{z:.3f}' for z in r['times'])+f" | {r['feasible_all']} |")
 lines.append(f"| — | joint vs restricted paired wins/ties/losses | {b.get('joint_vs_restricted')} | score gain {b.get('gain',0):.3f} | **advance {b.get('advance')}** |")
ref=[x['seconds'] for x in l['calibration'] if x['method']=='pyzx' and x['n']==50 and x['m']==8]
lines+=['','## Raw findings and scope','',f'Calibration anchor PyZX50-top8 repeated wall: '+', '.join(f'{v:.3f}s' for v in ref)+'. Shared-host timing varied materially even within calibration. Each non-anchor schedule timed once in randomized order; same 90% margin rule locked. Thus an over-budget result is a real prospective failure, not an invitation to re-select based on test timing. Timings not isolated from concurrent host workloads; no hard real-time guarantee.',
'',
'Costs include actual proposal generation, all valid-draft exact validation, selected compilation, compiled validation, and result choice; Python imports/model load/compiler startup separate. One host, no cross-host ratios.',
f"Setup wall {l['setup']:.3f}s, compiler build {l['compiler_build']:.3f}s, initialization {l['compiler_startup']:.3f}s. Calibration measured wall sum {sum(r['seconds'] for r in l['calibration']):.3f}s; heldout sum {sum(r['seconds'] for r in s['tests']):.3f}s.",
'',
'## Verification',
'All candidate roots, raw paths, compiler paths, validity, frame tie ordering, winners, weight/frame/source hashes saved. Independent reverse row-operation reconstruction verified counts: '+str(a['counts'])+'. No test-based scheduling or checkpoint updates. Raw and compiled schedules include repeated candidate sets with actual work repeated, not cached timing simulations.',
'',
'**Decision:** '+('At least one registered gate passes.' if any(b.get('advance') for b in a['budgets']) else 'No registered advancement. Scope of the finite-pool equation remains correct, but wall-calibrated scheduling as implemented is not deployment-qualified. The measured timing drift is an independent operational issue; a later isolated-resource calibration could test the mechanism, not rerank these heldout results. Preserve cheaper classical comparators and do not claim a quality win unless both methods meet a common actual wall constraint.')]
(P/'RESULTS.md').write_text('\n'.join(lines)+'\n')
