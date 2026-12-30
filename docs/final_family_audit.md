# Provisional family and privacy screening

The first automated audit covers38 newly reviewed real messages,7 additional
unreviewed candidates and36 historical development messages. It reads none of
the9 reserved candidates. All new messages remain unassigned and ineligible for
training; the audit does not modify human labels or promote annotation status.

## Findings

| Source | Rows | Possible links to seen development | Rows with screening flags |
|---|---:|---:|---:|
| Reviewed recent intake | 38 | 1 | 1 |
| Unreviewed older intake | 7 | 0 | 2 |

The45 pending messages fall into32 provisional connected components. Across all
81 messages there are66 components. These are automated grouping suggestions,
not32 confirmed independent new families.

The screening flags are one possible encoding problem and two long-digit
identifier patterns. They may be benign; a match does not establish a privacy
violation or justify automatic deletion. Review the flagged originals privately
before any release or final split assignment. Human label review and a privacy
checkbox do not replace this check.

No exact normalized-body pair or identical variable-masked-body pair was found.
There were23 pairs meeting the body-similarity threshold,9 matching-subject pairs
and one existing historical-family pair. A pair can satisfy multiple criteria;
do not sum these counts as unique duplicate pairs.

## Method and limitations

- Unicode NFKC/case/whitespace normalization for exact matching.
- A separate template representation masks bracketed redactions, URLs and digit
  sequences. This can deliberately group dates and identifiers together.
- Matching normalized subjects of at least8 characters suggest a link.
- Body character5-gram Dice similarity of at least0.85 suggests a link; both
  bodies need at least30 distinct shingles.
- Existing historical template groups remain connected. Connected components
  propagate a possible seen-development link across related pending messages.
- Email/URL/long-digit patterns, possible encoding damage, verification-code
  wording and missing/unzoned receipt times are flags only.

Shared boilerplate or generic subjects can overgroup unrelated notices. Wording
changes and provider aliases can hide true relationships. The thresholds are
screening heuristics, not a validated semantic duplicate detector. Neither an
unlinked message nor a component is automatically independent.

The one possible link to seen development must be adjudicated before that
candidate can enter an unseen-family test. Cross-reserved comparison remains
outstanding because this pass deliberately does not open reserved candidate data.
The severe label imbalance in the38 reviewed rows also remains unchanged:
36 non-urgent,1 urgent,1 unclear.

## Artifacts and next actions

```powershell
python src\audit_final_families.py --run runs\private\final_family_audit_v2
```

Use a fresh run directory; preserve previous audits. The private
family_suggestions.json contains row references, pair reasons and component
membership. It contains no copied message bodies, but remains private because
the references identify user records. Source data are never rewritten.

results/final_family_audit_summary.json contains aggregate counts and exact
source/runner hashes only. Seven fixture tests verify normalization, overlap
suggestions, reserved-input rejection, unchanged labels and the absence of
automatic split/approval decisions.

Before final data freeze: resolve the flagged rows privately, confirm provider
and template groups, complete the pending human reviews, then create a versioned
split manifest. Do not report this screening pass as a completed independence
audit or as additional human-reviewed data.
