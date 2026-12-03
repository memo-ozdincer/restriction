# Same-weight latent interface incompatibility survives the scalar alternative

[Registered plan](PLAN.md), [script](run.py), [all paired counts](results.json), [raw outputs and norms](raw.json.gz). Freeze exact existing context banks and all nine unique hard-tied recurrent checkpoints. Same-model cross/self predictions exactly reproduced prior saved arrays. No new input sampling, training, noise or GPU.

The computational-age effect was overwhelmingly resolved by scalar adjustment. Does same-weight context incompatibility also vanish if actual donor query's norm matches recipient? No for the strongest two native examples.

| Bank (both native entire trajectories correct) | Count | Unscaled donor final damages | Donor norm matched to recipient damages | Reciprocal recipient norm matched to donor damages | Original damage persists after matching norm, reciprocal receiver still works |
|---|---:|---:|---:|---:|---:|
|8/4 past rewired|2213|2|2|3|2|
|8/4 future rewired|2230|0|0|0|0|
|16/15 past rewired|853|26|48|33|19|
|16/15 future rewired|894|26|22|5|19|

These are event counts at fixed seams, not independent samples. No aggregate improvement claimed. Matching magnitudes sometimes makes behavior worse. A clean ordinary future interface generally works, particularly native tasks; rare incompatible native states are the scientifically interesting ones.

Exact witness seed44 CE t600, native case123: donor and recipient whole paths both correct (`[0,14,13,11]` and `[14,0,13,11]`), same bridge13 and identical final operation. Donor query norm9.7024, recipient10.8308. Actual donor→recipient outputs0; direction-preserving rescaling up to10.8308 still outputs0. Native recipient outputs11; reciprocal rescaling down to9.7024 still outputs11. Case111 also persists. These cannot be explained by that single scalar confound. No claim this proves a particular hidden code or general mechanism for frontier models. Related Hidden APIs and Latent Assembly already study reusable causal interfaces, so this is an observation to derive an experiment, not an unprecedented method.

Decision: keep direction/context-dependent computational portability as a stronger suspect than the dramatic but mostly scalar-induced age effect. The stronger next environment must have genuinely compositional operations, shared reasoning capacity and native unsaturated verifier gradients, not simply pointer recurrence with externally chosen hop count. The guarded program acquisition pilot does not yet supply that environment.
