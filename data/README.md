# Published data

210 synthetic messages in Hebrew and English. No private emails or screenshots are included.

| Partition | General | Targeted | Review status |
|---|---:|---:|---|
| Original v2 | 90 | 90 | AI-reviewed; only 18/180 sampled for later human review |
| Realistic pilot | 15 | 15 | All 30 human-reviewed, then 13 policy corrections |

Each arm is balanced across urgent/non_urgent/unclear. Original arms each contain 60 Hebrew + 30 English; reviewed arms each contain 9 Hebrew + 6 English. General and targeted are separate training conditions, not a random train/test split. Original groups have three rows per scenario. In the new pilot, general has 15 scenarios and targeted has five contrastive triples.

Messages were authored with ChatGPT assistance, not downloaded from a public SMS corpus. The author had seen development examples. The generation model/version was not recorded; this is a provenance limitation. These are frozen authored artifacts, not the outputs of a reproducible API generation run. Original shorter rows lack receipt timestamps. New rows include subject, receipt time and longer contextual text.

Only public provenance metadata was simplified. Text, subject, receipt time, labels and template groups match frozen experiments exactly; input_fingerprints.json verifies this. The original 180 training labels were not retroactively edited after the sample review. The reviewed 30 use policy-adjudicated labels. Post-discussion agreement is not an independent quality score.

The private collection contains 45 real notifications: 36 seen development rows (27 Hebrew, 9 English), plus 9 reserved candidates that still need human labels and split validation. Neither source text nor per-message predictions are public. No independent test score exists. Exclude the Indian SMS dataset and legacy public-import data from this experiment.
