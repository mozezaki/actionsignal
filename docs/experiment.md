> Historical midterm design. Its provisional December completion dates are superseded by [the final checklist](ActionSignal_Final_Checklist.md), targeting 9 January 2027. Frozen results below remain unchanged.

# Experimental design and progress

Question: can targeted synthetic examples improve three-class urgency recognition on real Hebrew/English notifications? The label depends on required action and time at receipt, not the subject category.

Baseline: character TF-IDF 3-5 grams, min_df=1, balanced logistic regression C=1, max_iter=2000, seed=42. Input is receipt time + subject + text; labels and review metadata never enter features. Groups, IDs and normalized exact texts must not overlap across train/evaluation. Semantic near-duplicates still require manual checks.

Qwen2.5:7b is a prompted local baseline, 7.6B Q4_K_M; temperature=0, seed=42, context=4096, max prediction tokens=64. Both prompts are saved. No LLM fine-tuning has been completed. Prompt authors saw development data. The linear classifier was trained.

Three separate comparisons:
1. Original 90 vs 90 synthetic training, original 15 real development messages.
2. Same frozen models/prompts on an additional 21 real messages; two human labels were corrected under policy v1.1 and existing predictions rescored. No new predictions were created during rescoring.
3. New reviewed 15 vs 15 training, evaluated on combined 36 seen real messages. Different training size, format and review status prevent a clean causal comparison with experiments 1-2.

Primary metric is macro-F1 (equal weight to three classes). Also report accuracy, urgent recall with denominator, false urgent alerts and unclear recall. Compare against always-non-urgent; class imbalance makes accuracy alone misleading.

Original learning curve: 30/60/90 rows per arm, scenario-group subsampling seeds 13/42/73, fixed model seed42 and original15 dev. General mean macro-F1 .559/.530/.555; targeted .335/.237/.302. Repeated full90 sets are identical, not independent replicates. Ranges show subset sensitivity, not confidence intervals. No steady size benefit was demonstrated.

Generation/review: vary domain, language, action requirement, deadline and optionality. Targeted triples change decisive context while keeping scenario stable. Reject contradictory timing, unclear references, unnatural wording and label-preserving edits that claim a changed label. The 30-row pilot had 17/30 first-pass agreement and 13 policy corrections. Both authored generation and adjudication can introduce bias.

Failed local generation is part of progress: the attempted 90-row batch stopped after a malformed first nine-row response, with repetition/language mixing and token-limit issues. Zero usable rows were added from that attempt. A smaller retry also failed schema/language checks. Keep the reviewed authored pilot; retry constrained one-row generation later.

Main risks: only six urgent development examples; repeated development access; incomplete human review of original synthetic labels; receipt-time and format mismatch; unseen sender/template transfer unmeasured. Do not tune against the reserved candidates. Validate sender/template grouping and obtain blind labels before final testing.

## Completion plan (Daniel owns each item)

Dates below are working targets, not confirmed course deadlines. Move them earlier if the official final is sooner.

| Target | Deliverable | Risk / fallback |
|---|---|---|
| Dec 22 | Independently label reserved candidates; validate split groups | Too few urgent cases: collect additional real messages before locking test |
| Dec 24 | Review and expand equal-size synthetic arms | Failed generation: small constrained batches plus manual review |
| Dec 27 | Train/fine-tune one chosen classifier and compare against frozen baselines | GPU/time limits: efficient encoder + trained classifier |
| Dec 29 | One final evaluation on locked unseen test; per-class error analysis | Small sample: report counts and uncertainty honestly |
| Dec 30 | Final presentation and repository submission | Confirm official deadline; finish earlier if needed |
