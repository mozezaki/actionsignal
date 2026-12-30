# Exploratory writing-system breakdown

The36 historical development rows do not contain independently verified language annotations. We partitioned them programmatically by the fraction of alphabetic characters in subject+body that are Hebrew Unicode letters: at least50% is Hebrew-majority, any smaller nonzero fraction is mixed/minority, and zero is no Hebrew letters. This produced27 Hebrew-majority and9 no-Hebrew-letter messages; no mixed/minority group appeared.

| Subset | Urgent | Non-urgent | Unclear | Total |
|---|---:|---:|---:|---:|
| Hebrew-majority | 5 | 15 | 7 | 27 |
| No Hebrew letters | 1 | 4 | 4 | 9 |

GLiClass mean macro-F1 across the same three seeds:

| Condition | Hebrew-majority | No Hebrew letters |
|---|---:|---:|
| General30-row pilot | 0.416 | 0.569 |
| General156-row expansion | 0.340 | 0.777 |
| General expanded pool,30 updates | 0.368 | 0.614 |
| Targeted30-row pilot | 0.422 | 0.668 |
| Targeted156-row expansion | 0.382 | 0.552 |
| Targeted expanded pool,30 updates | 0.340 | 0.502 |

The expanded general arm improved on the small no-Hebrew subset while declining on the larger Hebrew-majority subset. The targeted expansion declined on both. The Hebrew-majority subset scored lower in every condition. This is a useful development diagnostic, not proof that language caused the difference: class/domain mixes differ and the nine-message subset contains only one urgent message. One expanded-general seed was substantially weaker than the others on that subset (seed SD0.262). Do not promote the0.777 mean as reliable English performance.

No model was retrained. Predictions were aligned to all36 source IDs and gold labels; each run's development hash was verified. The report exposes only aggregate scores, supports, confusion matrices and hashes. Script-based grouping is not human language annotation, and absence of Hebrew letters alone does not prove English. These are posthoc results on repeatedly used development data.

Reproduce: `python src/summarize_script_slices.py` with the private development file and18 local saved prediction sets available. Output: `results/script_slice_development.json`. Public files alone cannot reproduce the private prediction aggregation. The next real review should explicitly verify language and maintain adequate class counts per language before any bilingual generalization claim.
