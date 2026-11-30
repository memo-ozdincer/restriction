# Scaling check on competent warm-start policies

The archival warm-start removed the native competence confound (87.4%
frozen train-moderate score, maintained across arms). The noisy branch has
only a modest heldout improvement at cap11, so apply the already registered
frozen scaling audit exactly to these better policies, with one extra
one-tick MLP continuation control. This determines whether modest cap11
gains still conceal cap12 or recurrent-time benefits. Same cap12 graph
construction, pairs, horizon and random hidden initial states; no further
training or selection. MLP's zero recurrence makes extra internal ticks
exactly redundant. Source differs from scale.py only file paths and mode list.
