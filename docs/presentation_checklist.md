# Presentation readiness: 15 minutes

Use the final Notification_Urgency_Midterm_Results.pptx, its PDF backup and the matching Hebrew notes. Slides 1-12 are the talk; 13-16 are appendix. GitHub has a public copy with private message excerpts removed.

## Today: finish in about one hour

1. **Understand the story (15 minutes).** Say the research question in one sentence. Explain urgent/non_urgent/unclear with one example each. Memorize 210 synthetic, 36 seen real development, 9 reserved candidates. Remember: targeted training has not consistently improved results.
2. **Read the Hebrew notes once (10 minutes).** Explain the figures aloud without memorizing every sentence. Understand why macro-F1 matters and why a 2/2 recall result is fragile.
3. **Rehearse the full talk (15 minutes).** Use the timing table below. Speak from slide headings. Show the actual input/output example. Do not present appendices unless asked.
4. **Practice questions (10 minutes).** Answer novelty, 48-hour threshold, synthetic label quality, negative results, private-data reproducibility, and unseen-test limitations. Answers are in the Hebrew notes.
5. **Check the setup (5 minutes).** Open both PPTX and PDF offline; confirm the slide images and text look correct. Run repository tests once. Have the PDF available even if PowerPoint fails. No live Ollama or internet-dependent demo is required.
6. **Freeze (5 minutes).** Keep these filenames, back them up, and stop changing experiments before the midterm. Rehearse once more on presentation day.

## Timing

| Slides | Focus | Time |
|---|---|---:|
| 1-2 | Question, refined scope, labels | 2:00 |
| 3 | Three papers and what they motivate | 1:40 |
| 4-5 | Data and interpreted EDA | 2:15 |
| 6-7 | Generation, review and comparison design | 2:30 |
| 8-9 | Results, baseline comparison and tradeoffs | 3:00 |
| 10-11 | Actual model example, errors and limitations | 2:40 |
| 12 | Concrete completion plan | 0:55 |
| **Total** | **Core talk** | **15:00** |

## Numbers to know

- Original15: general90 accuracy9/15, macro-F1 .555; targeted90 5/15, .302.
- Additional21: general90 and targeted90 both9/21, macro-F1 .411 vs .324. Revised Qwen14/21 but macro-F1 .400 and no unclear detections. Always-non-urgent13/21.
- Combined36, new reviewed15/arm: general16/36 macro-F1 .432, urgent3/6; targeted14/36 macro-F1 .344, urgent1/6. These use different training data from the first two comparisons.
- All scores are development results. Nine reserved messages are candidates, not a completed test set.
- Review agreement is not model accuracy. Original18 first-pass15/18; new30 first-pass17/30, then13 policy corrections.

## A concrete explanation

“Confirm attendance by tonight” is urgent. “Optional registration closes tonight” is non-urgent. “Upload the missing document” without timing is unclear. The model must recognize required action and timing, rather than reacting to a topic or the word ‘deadline’ alone.

## What to say if challenged

- Novelty: controlled application of targeted synthetic contrasts to multilingual notification urgency; counterfactual augmentation itself is established.
- Weak results: the pipeline works, but the hypothesis has not been supported consistently; errors identify the next experiment.
- Threshold: 48 hours is an operational definition, not a universal fact; sensitivity testing is future work.
- Test set: repeated development access prevents generalization claims. A locked unseen test remains future work.
- Fine-tuning: linear classifiers were trained; Qwen was prompted, not fine-tuned.

## Before leaving home

Charge laptop, bring charger/adapter, download PPTX/PDF/notes, verify offline opening, silence notifications, open title slide, keep notes separate. Use the private redacted deck for class; use Public_Midterm.pdf for public sharing.

## Requirement coverage

| Professor's requirement | Evidence |
|---|---|
| Refined task and proposal changes | Slides1-2 |
| Three scientific papers, methods/data/results/limits | Slide3; appendix16 |
| Acquired/generated data and interpreted EDA | Slides4-6 |
| Implemented baseline and actual measured results | Slides7-9; appendix15 |
| Actual data/model input-output and error analysis | Slides10-11 (private deck has redacted excerpt) |
| Owner, dates, outputs, risks and final submission | Slide12 |

Guide: https://www.apartsin.com/teaching/guides/midterm-presentation.html
Repository: https://github.com/mozezaki/finance-alert-synthetic-data
This is a progress presentation, not a claim of a completed final project or guaranteed grade.
