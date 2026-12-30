# Dot email candidate intake

Daniel requested mailbox collection through Dot on 30 December 2026. The received file contains99 candidates, not the requested maximum150. A parsed-text structural/overlap audit is complete; original-byte verification and human review remain pending. See [audit findings](dot_email_candidate_audit.md). Do not count these candidates as accepted evaluation data.

Keep `ActionSignal_Real_Email_Candidates.csv` under `data/private/`. Run:

```powershell
python src/audit_email_candidates.py --csv data/private/ActionSignal_Real_Email_Candidates.csv
```

The command validates the requested21-column UTF-8 schema, AI-only status and disabled training/generation flags. It checks timestamp syntax/timezones, exact normalized body duplication and formula-like cells. It prints aggregate counts only and never changes the input. An error rejects the file for intake; warnings require inspection. Escaping is preserved, never guessed away.

Passing is not approval: verify receipt evidence, redaction, scope and family overlap with existing development/reserved messages. Sender Date is not verified receipt. Suggested labels must remain separate from human decisions. Do not place body text, sender identifiers or private review outputs on GitHub. Do not reuse reserved test messages for generation.

Dot's semantic screening means these candidates are AI-reviewed, not an unseen blind collection. Partition decisions must account for this exposure and any earlier development use. Human review and a documented group audit remain required before validation/test assignment. A richer real dataset takes priority over expanding synthetic volume after the negative156-per-arm experiment.
