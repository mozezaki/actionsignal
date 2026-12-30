# Varied cutoff training batch

120 new fictional messages: 60 per arm, 20 per class per arm, 30 Hebrew and 30 English per arm. Five domains contribute 12 rows per arm each. The cumulative accepted new inventory is 312; 2,088 remain toward 2,400.

Required-action deadlines range from 30 minutes to 48 hours for urgent examples and 48 hours 15 minutes to eight days for non-urgent examples. Unclear examples omit a deadline. Eight examples sit exactly at the inclusive 48-hour threshold. Targeted groups keep the situation fixed while changing the deadline; general groups use separate scenarios.

Authoring and review were performed by the same assistant. These are explicitly AI self-reviewed training rows, not human-approved gold. All 120 labels agree with the policy engine on authored facts; this does not validate extraction from text. Exact duplicates and cross-family character-shingle Dice scores >=0.85 were checked against the previous 192 rows and within the batch. Similarity checks do not establish semantic independence.

The frozen generation plan still sets every receipt clock to 10:00; broader clock and timezone coverage remains unfinished. Boundary labels implement the project's formal policy, not measured human urgency judgments. No real or reserved evaluation text was read to author this batch.

Reproduce from `src/author_boundary_batch4.py` in a checkout without its existing output directory. The script refuses overwrites. Provenance and file hashes are recorded in `results/assistant_boundary_batch4_review.json`. Model results still use the first 60 training messages; this batch has not been used for training or evaluation.
