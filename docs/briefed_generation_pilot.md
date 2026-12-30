# Briefed local-generation pilot

Twelve additional synthetic training messages were reviewed:6 per arm,2/class per arm,6 English and6 Hebrew overall. The new accepted total is72, not2400. None has human approval. The earlier60 and their experiments remain unchanged.

The assistant authored fictional scenario briefs without real-message inputs. A pinned local Qwen3-4B-Instruct-2507 checkpoint drafted English messages for both arms. The assistant then reviewed all twelve drafts, repaired three English messages and adapted six messages into Hebrew. Three English messages were retained unchanged. Hebrew rows are synthetic adaptations, not naturally received Hebrew data. The reviewer knew the briefs and intended labels, so this is not independent annotation.

The first attempt failed the literal-evidence gate and included classification-style commentary. The second prompt explicitly requested direct address and exact evidence copying. All12 then passed structural validation, but semantic review still found receipt/classification commentary, an added task, unsupported framing and awkward appointment wording. Passing JSON/schema checks is not semantic approval. Raw failed attempts remain local; the successful draft texts and explicit review decisions accompany the reviewed dataset.

Targeted payment messages form a deadline contrast: the same studio fee is due26h after receipt,146h after receipt, or at an unspecified time. The appointment contrast distinguishes required confirmation, an optional form with the same near cutoff, and contact with unspecified timing. General messages use separate fictional situations. Both arms use the same draft/adaptation workflow.

Files under `data/synthetic/briefed_reviewed_v1/` contain drafts, decisions, reviewed rows and separate arm files. `results/briefed_generation_pilot_review.json` records hashes/counts. The scripts refuse to overwrite prior artifacts. The generator now reproduces the second-attempt prompt; the first-attempt prompt and response are preserved in its local manifest/log.

This pilot is not approval for unattended mass generation. It covers only payments and appointments; the full planned domain balance remains outstanding. Its generation method differs from the original assistant-authored60, so future matched experiments must retain method strata and report composition. No new model experiment has been run on these12 rows. Exact text/ID duplicates against the earlier60 were checked; this does not establish semantic independence from all prior data.

Reproduce local drafts with `python src/generate_briefed_pilot.py`, then apply the explicit recorded review with `python src/review_briefed_pilot.py`. GPU/model cache and fresh output paths are required. Sampling/hardware changes can alter generated wording; recorded review decisions require checking against any newly generated text.
