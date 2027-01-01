# Real split-group audit: 1 January 2027

The current 2,709-message inventory represents **268 conservative split groups**, not 2,709 independent observations. This audit does not assign a train/validation/test split. Every inventory row is already development-exposed and AI-labeled; grouping cannot turn it into an independent final-test example.

| Check | Result |
|---|---:|
| Real inventory rows | 2,709 |
| Exact normalized unique bodies | 2,709 |
| Numeric-masked unique bodies | 2,709 |
| Original contributor/mailbox groups | 269 |
| Combined source/family/similarity groups | 268 |
| Largest combined group | 79 messages |
| Groups containing urgent labels | 55 |
| Groups containing non-urgent labels | 240 |
| Groups containing unclear labels | 166 |
| Groups containing all three labels | 52 |
| Urgent messages | 88: 28 NUS / 60 Enron |
| Automatically flagged reserved candidates | 1 of 60 |
| Development messages in the linked group | 14 |

## Method

`audit_working_real_groups.py` joins messages transitively when they share a contributor/mailbox, a known similarity family, or a fresh character-similarity edge. The character screen uses TF-IDF `char_wb` 3–5-grams, numeric masking and cosine threshold 0.90. Stable component IDs are hashes of sorted member IDs. Missing source/family metadata fails the audit rather than creating an apparently independent singleton.

The fresh comparison found one internal pair above threshold (0.907565). Full-text inspection of these two development messages showed distinct active messages with a long shared confidentiality footer. Both source messages remain in the inventory, and their conservative group remains joined. This is not a confirmed semantic duplicate. The reading is recorded separately as pair adjudication; it did not alter urgency labels or their annotation origins.

The reserved comparison found one possible link at 0.904881 to a development message already present in frozen v1. The vectorizer is refitted on the current comparison corpus, so IDF weights and threshold crossings can differ from earlier audits. Earlier zero-link or exclusion reports describe their own frozen inputs and are not retroactively overwritten. Character-similarity flags can also reflect boilerplate; this flag is a precautionary hold, not proof that the active messages are duplicates.

## Reserved-candidate safeguards

There is zero direct contributor/mailbox overlap with the reserved source groups. The one textual flag is still propagated conservatively: 14 development messages in its connected group receive an overlap hold in a private sidecar. `propagate_reserved_group_holds.py` uses only IDs and source metadata to hold all reserved candidates in the linked source group. In this reservation, that group contains one candidate.

The resulting reserved sidecar has **one held candidate and 59 unflagged candidates**. Unflagged does not mean independent, human-labeled, privacy-cleared or test-approved. The original 60 reservations remain unchanged and semantically unread; the private nine are untouched. Neither reserved bodies nor private per-row linkage records are published.

Any prospective evaluation lock must consume these hold records and retain source/family groups intact. It must also finish the broader semantic, label, receipt and privacy review. A row-level random split of the current development inventory would not provide the independent evaluation promised by the final protocol.

## Evidence and reproduction

- [Working group audit](../results/real_working_group_audit_followup002.json)
- [Reserved-group hold summary](../results/reserved_group_hold_followup002.json)
- [Input inventory provenance](../results/real_inventory_review_followup_002.json)

The private commands are:

```powershell
python src/audit_working_real_groups.py --input <working-inventory.jsonl> --out <fresh-private-audit-folder> --report-name <new-report-name>
python src/propagate_reserved_group_holds.py --audit <private-audit-folder> --out <fresh-private-hold-folder>
```

Both preserve existing outputs and input bytes. The public lineage check, `python src/check_working_real_progress.py`, verifies counts and hashes without reading real or reserved bodies. Five fictional-fixture tests cover transitive joins, ordering stability, namespace separation, hold propagation, missing metadata and prevention of automatic test approval. These checks reduce split mistakes; they do not certify semantic or model-pretraining independence.
# Latest review-only subset

Follow-up 003 removes 11 unsuitable or unresolved messages from the audited 2,709-row snapshot below. The resulting 2,698 rows retain 267 nonempty conservative groups, including all 14 development rows with overlap holds. Source text and context are unchanged. The [inheritance report](../results/real_inherited_groups_followup003.json) preserves connected groups and holds without rereading reserved bodies; it does not redo similarity screening or certify independence. The frozen 594-reference comparison still uses its original 135 groups.

