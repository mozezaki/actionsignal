# Frozen development results — 20 December 2026

No independent test has been evaluated. Do not combine different evaluation cohorts or training sizes.

## initial15: 15 real development messages

| Model | Train rows | Accuracy | Macro-F1 | Urgent recall |
|---|---:|---:|---:|---:|
| general | 90 | 0.600 | 0.555 | 0.250 (n=4) |
| targeted | 90 | 0.333 | 0.302 | 0.000 (n=4) |
| qwen_original | prompted | 0.400 | 0.200 | 0.000 (n=4) |
| qwen_revised | prompted | 0.400 | 0.280 | 0.250 (n=4) |
| Always non-urgent | none | 0.400 | 0.190 | 0 |

## additional21: 21 real development messages

| Model | Train rows | Accuracy | Macro-F1 | Urgent recall |
|---|---:|---:|---:|---:|
| general | 90 | 0.429 | 0.411 | 1.000 (n=2) |
| targeted | 90 | 0.429 | 0.324 | 1.000 (n=2) |
| qwen_original | prompted | 0.571 | 0.403 | 0.500 (n=2) |
| qwen_revised | prompted | 0.667 | 0.400 | 0.500 (n=2) |
| Always non-urgent | none | 0.619 | 0.255 | 0 |

## combined36: 36 real development messages

| Model | Train rows | Accuracy | Macro-F1 | Urgent recall |
|---|---:|---:|---:|---:|
| reviewed_general15 | 15 | 0.444 | 0.432 | 0.500 (n=6) |
| reviewed_targeted15 | 15 | 0.389 | 0.344 | 0.167 (n=6) |
| Always non-urgent | none | 0.528 | 0.230 | 0 |

No consistent targeted-training advantage is established. Revised Qwen improves accuracy on additional21 while missing every unclear case. The new targeted pilot reduces false urgent predictions (1 vs9) but misses five of six urgent messages. More data alone did not yield a steady gain in the original learning curve.
