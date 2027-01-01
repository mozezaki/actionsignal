# Current source and model status - 30 December 2026

**1 January 2027 update:** the working real inventory now has 2,698 messages (706 assistant-reviewed labels and 1,992 model suggestions). Synthetic material consists of 2,400 frozen training rows plus 600 separate extension candidates. Twelve fixed TF-IDF/GLiClass runs completed on 594 assistant-labeled references; all four fixed Qwen variants also completed on those same references. These are development agreement results, not independent final-test scores. See the [current checklist](ActionSignal_Final_Checklist.md), [594-message results](expanded_ai_agreement_results.md), [Qwen results](qwen_expanded_agreement_results.md), and [source distribution check](source_distribution_check_20270101.md). The dated status below is retained as history.

This status supersedes the historical planning snapshot below. Full evidence is in the linked reports; downloaded rows, provisional labels and human gold are separate counts.

- Real public pool:488 NUS SMS and500 Enron candidates screened.180 messages have assistant semantic reviews, yielding157 provisional AI labels. These are development-exposed, not human gold.60 additional candidates remain reserved for Daniel's label-blind review.
- New annotation lead:the Sappelli Enron CSV contains1145 rows across1120 IDs.112 non-repeated IDs have concordant immediate-reply annotations, all112 now match SQL-source bodies. The newer-CMU cross-check passed zero fresh candidates because of body differences or exposed/reserved mailboxes. Codebook verification and current-policy labels remain pending. Zero accepted urgency labels from this source. See [the follow-up source audit](real_source_followup.md).
- Accepted new synthetic training data:312 messages,156/arm, explicitly AI self-reviewed. Historical210 and public raw synthetic imports remain separate. See [the inventory](../results/new_synthetic_inventory.json).
- GLiClass:actual full-weight pilot training completed for both30-example arms at three seeds. TF-IDF used matching data. Qwen3-4B ran zero-shot, three-shot and extraction-plus-policy experiments. None has completed final locked real evaluation.
- [Temporal diagnostic](temporal_diagnostic_v1.md):six GLiClass pilot checkpoints failed the receipt-dependent boundary transitions; unchanged Qwen extraction-plus-policy classified23/24 fictional cases correctly. This is diagnostic development evidence only.
- Both Qwen3-4B and Qwen3.5-4B ran locally. Early native-Hebrew generation attempts failed quality screening; a later12-row brief-guided trial required assistant repairs/adaptation. Do not treat model availability as bulk-generation quality approval.
- Recent related work includes PersoNo's personalized mixed-reality urgency task. Do not claim that notification urgency classification or applying LLMs to it is new.

Final human review, source/family validation, policy clarification, full matched training expansion and locked-test comparisons remain outstanding.

## Historical planning snapshot (superseded where status differs)

# Final source and model decisions — checked30December2026

## Data

| Candidate | Evidence | Decision |
|---|---|---|
| [NotifAI:charlesfeng1](https://huggingface.co/datasets/charlesfeng1/notifai-dataset) | Card says Claude-generated, English/Chinese, Apache2.0. Downloaded training file has10,800 rows despite card's16,000 claim. | Best current public synthetic candidate pool. Keep8,450 English-script unique candidates quarantined; reannotate, group and audit before using. Not a real test set. |
| [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) | Real SMS gathered for spam research; substantial casual student text. Labels are spam/ham, not urgency; no receipt context established. | Backup legitimate-message source after license/access and row review. Do not map ham to non-urgent. Not downloaded in this iteration. |
| [BANKING77](https://huggingface.co/datasets/PolyAI/banking77) | English banking intent queries,77classes; CC-BY4.0. | Related work or vocabulary reference, not incoming notices or urgency gold. Do not pad dataset counts with it. |
| [FinEE](https://huggingface.co/datasets/Ranjit0034/finee-dataset) | Indian banking entity extraction; mixed/synthetic provenance and unrelated labels. | Excluded from core, consistent with user's preference. |
| [AmI2018](https://github.com/komis1/ami2018-notifications) |176,195 notification events; documented fields concern device state/response time rather than message body. | Not suitable for this text task on the documented schema. Large event count does not solve our data gap. |
| Private real notices | Existing36development+9reserved candidates; new38review candidates. | Primary route to relevant Hebrew/English evaluation. New candidates require human scope/privacy/label and family checks. |

The new NotifAI source is distinct from the old2796gauravc/notifai-notifications-en import. Do not silently merge their counts or license assumptions.

## Models

- [GLiClass multilang mini](https://huggingface.co/knowledgator/gliclass-multilang-mini):model card lists Hebrew among20 training languages, Apache2.0, approximately288M parameters in its comparison table. Proposed main fine-tuned classifier. Official throughput is not a latency prediction for our machine.
- [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507):official4B instruction checkpoint, Apache2.0, non-thinking output. Proposed zero/few-shot and extraction baseline; optional LoRA. Not yet downloaded or benchmarked here.
- [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B):considered as an efficient embedding baseline; not selected as a core model so the main neural experiment includes actual fine-tuning rather than only frozen feature extraction.
- TF-IDF+logistic regression remains an interpretable cheap control, not the claimed innovation.

## Novelty boundary

Counterfactual augmentation is established (see related_work.md). Our proposed contribution is its controlled application to required action, receipt-relative deadlines and explicit missing context in Hebrew/English notification triage, with separate real-world and contrast-consistency evidence. Model novelty is not a claim of inventing a new architecture. No measured improvement from the new proposal exists yet.

## Source snapshot

Pinned NotifAI revision:e641bb311e31c6582143866eed37c88adf1ed8f9.
Downloaded file SHA256:4e66f9070c5c9bf6bad30fc414feecf07ec6a5c9f7b72980edd00abf632546c9.
Scripts preserve the source card and byte snapshot in ignored local data/external/. Only aggregate intake evidence and downloader code belong in the public repository until redistribution details and privacy checks are complete.


Generator screening update30Dec2026: Qwen3-4B-Instruct-2507 and
[Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) both ran locally, but the tiny
native-Hebrew generation samples failed quality screening. The latter is pinned
at851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a and uses the official
[text-only loader](https://huggingface.co/docs/transformers/model_doc/qwen3_5).
These tests do not measure their classification accuracy. The current60-message
review pilot is separately assistant-authored, with explicit non-replayable
interactive-generation provenance. No model-quality improvement is claimed.


Possible additional real-English source: the original researchers'
[NUS SMS Corpus repository](https://github.com/kite1988/nus-sms-corpus) lists55,835
English SMS in its March2015 release. This has not been imported. Verify the
release's license/attribution, receipt-time semantics, country metadata and scope
before use. Do not assume its informal SMS are urgency-labeled or representative
of modern service notifications. The authors request citation of Chen and Kan2013;
no email has been sent to them.
