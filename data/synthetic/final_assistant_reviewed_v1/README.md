# AI-reviewed synthetic pilot

60 fictional messages:30 per arm,30 Hebrew/30 English,20 per label.
58 unchanged first-pass accepts and2 wording corrections. All decisions are
assistant self-review, not human approval or independent agreement.

reviewed.jsonl contains all60 rows. general.jsonl and targeted.jsonl contain
the equal-size30-row training arms. Keep the original candidate source and
assistant_review_decisions.json in the sibling pilot directory for provenance.
summary.json records counts and hashes. See docs/assistant_review_round1.md.

These rows are training data, never a real-world test set. Keep scenario siblings
together. Exact interactive model revision/seed is unavailable. Do not describe
this as reproducible model generation or independently human-validated data.
