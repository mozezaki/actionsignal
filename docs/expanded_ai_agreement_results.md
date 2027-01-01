# Expanded real-message AI-reference agreement

All twelve planned runs completed on **594 AI-labeled development messages** across 135 conservative source/family groups. There are 87 urgent, 280 non-urgent and 227 unclear references. These are assistant annotations, not independent human gold. The original 36-message results and final-evaluation protocol remain unchanged.

| System | General macro-F1 agreement | Targeted macro-F1 agreement | General / targeted seed SD |
|---|---:|---:|---:|
| tfidf | 0.226 | 0.199 | 0.000 / 0.000 |
| gliclass | 0.345 | 0.361 | 0.038 / 0.023 |

Every seed is included; TF-IDF repeated a deterministic solver. Existing GLiClass checkpoints were reused without retraining or selection. All twelve historical control prediction sets reproduced before the new comparison. No reference label, explanation or group ID was included in model features.

## Paired group-bootstrap intervals

Targeted minus general macro-F1 agreement; 5,000 paired resamples of source/family groups, seed 42. Intervals condition on the AI labels and selected messages.

| Model | Training seed | Difference | 95% percentile interval |
|---|---:|---:|---|
| tfidf | 42 | -0.027 | [-0.051, -0.004] |
| tfidf | 123 | -0.027 | [-0.051, -0.004] |
| tfidf | 2026 | -0.027 | [-0.051, -0.004] |
| gliclass | 42 | -0.000 | [-0.044, +0.043] |
| gliclass | 123 | -0.033 | [-0.064, +0.000] |
| gliclass | 2026 | +0.079 | [+0.033, +0.121] |

## Interpretation and limits

The absolute agreement is weak. TF-IDF recalls none of the 87 urgent references in either arm. Mean urgent recall is 0.310 for general GLiClass and 0.368 for targeted GLiClass, so most urgent reference cases are still missed. There are zero invalid outputs across the twelve runs; poor results cannot be explained by parse failures.

GLiClass's mean targeted-minus-general change is about +0.015, but individual seed effects range from -0.033 to +0.079. Two of its three paired group-bootstrap intervals include zero. This is not a robust overall targeted-training advantage. TF-IDF declines by about 0.027; its three repeated seed results are identical.

All GLiClass runs truncate the same 122 of 594 inputs (20.5%) at the fixed 384-token limit, while TF-IDF uses full inputs. This is an observed limitation, not proof that truncation caused the errors. A longer-input experiment would require a separate prospective amendment and must retain these results.

Descriptive source slices also differ: mean GLiClass agreement is 0.361 / 0.390 on Enron and 0.298 / 0.271 on NUS (general / targeted). TF-IDF is 0.249 / 0.209 on Enron and 0.184 / 0.184 on NUS. These post-run slices show that the mean masks source-dependent behavior; they do not establish a causal explanation or a population result.

This larger comparison describes agreement with assistant annotations on historical English NUS/Enron material. It is keyword/model-screening enriched, contains previously exposed development data, and may overlap model pretraining. It does not establish real-user accuracy, modern notification coverage or native Hebrew performance. No result should be relabeled as an independent final test.

The public aggregate report includes every confusion matrix, class support, urgent recall, invalid-output count, measured input truncation, latency and GPU allocation. Source and truncation slices were added after initial TF-IDF scores as descriptive diagnostics; they are not preregistered confirmatory findings.

The fixed 384-token GLiClass limit is preserved and measured with actual dataset formatting. TF-IDF uses complete inputs. All private input bodies and per-message predictions remain private. The separate 600-row synthetic extension was not used in these models.

[Frozen protocol](expanded_ai_agreement_protocol.md) · [Plan](../results/expanded_ai_agreement_plan.json) · [Full aggregate results](../results/expanded_ai_agreement_results.json)

Reproduce locally with the private frozen references and saved checkpoints using the protocol commands, then `python src/summarize_expanded_ai_agreement.py --run-root runs/private/expanded_ai_agreement_v1`. Existing results are never overwritten.
