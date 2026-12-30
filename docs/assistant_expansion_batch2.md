# Second assistant-authored expansion batch

Added60 fictional messages under previously unused specification IDs100–109 in each arm. Each arm contains30 rows:10/class,15 Hebrew,15 English and6/domain across payments, appointments, deliveries/services, administration and personal/work notices. General examples use different situations; targeted triples retain a situation while changing required action, completion or missing timing. All use the frozen plan's receipt timestamp.

The assistant authored the messages and recorded explicit, non-blind self-review notes. This is not independent human approval or an API generation log; an exact assistant model revision/seed is unavailable. Native authored Hebrew in this batch is distinguished from the six adapted Hebrew messages in the earlier local-draft trial. No real-message text is read by the authoring script.

Checks passed for class/language/domain matching, length, literal evidence, unique IDs and exact bodies against the preceding72 rows. No cross-family character5gram Dice match at or above0.85 was flagged. This does not prove semantic independence; related action patterns can recur across fictional settings. General group IDs are allocation buckets, not confirmed shared semantic families. Both arm files pass the existing training/development overlap and approval-attribution guards.

Current new accepted total:132 (66/arm), leaving2268 toward2400. Each arm now has22/class and33/language. Domains are matched between arms but cumulative counts are15 payments,15 appointments and12 each in the other domains, due to the earlier12-row trial. The historical210, imported NotifAI data and all real labels are excluded from this total.

Data: `data/synthetic/assistant_expansion_batch2_v1/`. Reproduce the authored artifact with `python src/author_expansion_batch2.py` only into a fresh output directory; it preserves prior accepted batches. Recompute the cumulative audit with `python src/audit_new_synthetic_inventory.py`. Hashes and attribution are in `results/assistant_expansion_batch2_review.json` and `results/new_synthetic_inventory.json`.

No new model run used this batch. Existing30/arm scores and the72-row presentation draft remain frozen historical snapshots until explicitly revised. Final human-review and independent-test gaps remain unchanged.
