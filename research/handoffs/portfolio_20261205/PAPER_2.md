# Paper 2 handoff

## F13 — a correct next computation beneath a wrong readout

In the frozen native permutation-map composition model, one row's decoded destination is wrong at age4 even though its attention query selects the correct address (margin13.1293). At age5 the native head still selects address1 despite the prior wrong decoded value2, and the next readout recovers the correct destination10 (margin .08364).

This is a concrete distinction between the representation used by the next operator and the answer exposed by the readout. A later transition can recover while carrying the original continuous state. Query and value interventions isolate the roles further: among 42 eligible n64 length4 maps, raw query addresses were all correct on32, fresh query on42, yet raw values leave exact output maps on only5.

[Exact trace, controls and source](../../experiments/consequence_council_20261203/latent/RESULTS.md).

## F12 — correct decoded value does not establish a reusable latent state

Frozen Kohli model: atomic map2,000/2,000; externally segmented continuations, 192 queries; hard and soft token carry192/192, raw latent carry87/192. Same decoded prefix entity from distinct histories could yield different downstream results under raw-state transfer. The raw witness for entity195, with two suffix targets14 and152, produces both correct answers from one history and105,111 from another. Prefix-vector norms901.94 and614.69 versus mean entity-embedding norm9.42.

[Full frozen model report](../../experiments/moonshot_council_20261203/reuse_llm_pilot/RESULTS.md) · [Atomic competence control](../../experiments/moonshot_council_20261203/reuse_llm_pilot/atomic_transfer/RESULTS.md) · [Native cross-age stability](../../experiments/frontier_kohli_native_stability_20261203/RESULTS.md).

## Connection to certified recurrent computation

These observations give a complementary empirical illustration of the distinction between a correct decoded output and an invariant internal state that supports subsequent computation. The corresponding proof-level evidence in Paper 2 is the trained NAND invariant-region certificate, and the native recurrent certification work that distinguishes transient, valid and wrong invariant states.

[15+5D certificate](../../experiments/noise_nand_timing_certificate/CERTIFICATE.md) · [Native transient induction](../../experiments/paper2_native_transient_induction_20261203/RESULTS.md) · [Automated certification census](../../experiments/paper2_automated_certification_20261203/RESULTS.md).
