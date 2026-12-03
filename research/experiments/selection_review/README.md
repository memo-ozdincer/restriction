# Independent review of larger frame screening and native rank inversions

All 108 development inputs differ exactly from all 108 held-out public inputs. The 72 separately drawn dense inputs also differ from the public qualification inputs. The larger solver prices its outer frame without consulting the learned residual policy or its completed circuit. Verification rebuilt the full labeled binary map for both finalist policies on every one of the 180 targets. The selected frames coincide exactly with the first eight ranks under (outer cost, original index) calculated from the complete fifty-frame bank. The eight raw paths agree exactly with those produced within the larger bank. [Independent reconstruction](check.py) · [Numerical results](audit.json)

| Panel | Screen eight, compile eight | Generate fifty, compile eight | Shorter / equal / longer for screening |
|---|---:|---:|---:|
| Public | 32.00 | 31.926 | 3 / 94 / 11 |
| Dense | 50.319 | 49.958 | 1 / 57 / 14 |

The public 13,631 versus 81,511 logical steps represent 12,697 versus 72,632 unique states after caching. The analogous dense counts are 13,092 versus 80,853 logical and 12,446 versus 74,293 unique. Candidate-level failures occurred, but both policies solved every target and charged all failures. Initial layout relabeling is undone. Wall times for the fifty arm in the primary table include compiling one winner, while the stronger eight-finalist control runs as a distinct cached-rollout postprocessing step. Gains apply to the entire reduction plus compiler system. The learned policy operates only on the eight-wire residual.

On ARM, best native instruction count among the eight rewritten candidates required retaining a strictly longer original draft on 57 of 100 targets; even retaining every draft tied for shortest post-rewrite CNOT count missed the native winner on 34. Among 679 rewrites reducing CNOT count, 310 yielded fewer native instructions, 235 tied and 134 yielded more. These are static instruction counts. Physical batch timings cover small hot kernels with independent train/test timing rounds, one host, and substantial sharing of memory traffic and control overhead. Multiple microarchitectures, compilers and operating conditions can change rankings. Selection after directly observing native code tests a deployment procedure, not neural learning.

## Strong classical CPU code-size comparator

We implemented the Boyar–Matthews–Peralta straight-line heuristic with the published sum-of-distances and norm criteria, with one deterministic and seven randomized tie resolutions. All 800 programs passed exhaustive binary-input checks on both physical backends. Allowing intermediate temporaries is appropriate here because these are ordinary CPU functions. Selection minimized native bytes separately for each target and backend.

| Source portfolio | arm64 mean bytes | x86-64 mean bytes |
|---|---:|---:|
| Deterministic classical program | 89.92 | 131.49 |
| Best of eight classical programs | 89.12 | 120.42 |
| Native-best rewritten neural draft | 95.76 | 129.81 |

The neural candidates still produced a strictly smaller function on one ARM and fourteen AMD targets. Overall the classical portfolio wins the static-size comparison. Throughput for this extra control was not benchmarked. Source SHA-256 was identical across architectures. CPU job 3012649 completed on Trillium; its run log records the staging digests, compiler and completion. [Original algorithm](https://doi.org/10.1007/s00145-012-9124-7) · [arm64 paths and disassembly](bp-arm.json.gz) · [AMD paths and disassembly](bp-amd.json.gz) · [Scheduler log](3012649.log)
