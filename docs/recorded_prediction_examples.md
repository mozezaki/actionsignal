# Recorded predictions on public synthetic examples

These are measured outputs from saved runs, not invented illustrative predictions. All24 rows and all six GLiClass checkpoints are included in [the JSON evidence](../results/temporal_prediction_examples.json). The cases are synthetic and development-designed; no real-message accuracy claim follows.

The same required-message body can receive different policy labels when its receipt changes. A model that always predicts urgent may get the48h example right while failing the49h and missing-receipt variants. Correct predictions alone do not prove time reasoning.

G/T columns are general/targeted training arms at1,200 examples each; seeds are listed explicitly. Q is Qwen extraction plus policy.

| Family / variant | Policy | G42 | G123 | G2026 | T42 | T123 | T2026 | Q |
|---|---|---|---|---|---|---|---|---|
|audio_licence_49h|N|U|N|N|N|U|N|N|
|audio_licence_48h|U|U|N|N|N|U|N|U|
|audio_licence_47h|U|U|N|N|N|U|N|U|
|audio_licence_missing_receipt|C|U|N|N|N|N|N|C|
|audio_licence_optional_decoy|N|N|N|N|N|N|N|N|
|audio_licence_resolved|N|N|N|N|N|N|N|N|
|auction_form_49h|N|U|N|N|N|U|N|N|
|auction_form_48h|U|U|N|N|N|U|N|U|
|auction_form_47h|U|U|N|N|N|U|N|U|
|auction_form_missing_receipt|C|U|N|N|N|N|N|C|
|auction_form_optional_decoy|N|N|N|N|N|N|N|N|
|auction_form_resolved|N|N|N|N|N|N|N|N|
|observatory_roster_49h|N|U|N|N|N|U|N|N|
|observatory_roster_48h|U|U|N|N|N|U|N|U|
|observatory_roster_47h|U|U|N|N|N|U|N|U|
|observatory_roster_missing_receipt|C|N|N|N|N|N|N|C|
|observatory_roster_optional_decoy|N|N|N|N|N|N|N|N|
|observatory_roster_resolved|N|N|N|N|N|N|N|N|
|mosaic_catalogue_49h|N|U|N|N|N|U|N|N|
|mosaic_catalogue_48h|U|U|U|U|N|U|N|U|
|mosaic_catalogue_47h|U|U|U|U|N|U|N|U|
|mosaic_catalogue_missing_receipt|C|N|N|N|N|N|N|C|
|mosaic_catalogue_optional_decoy|N|U|N|N|U|N|U|U|
|mosaic_catalogue_resolved|N|N|N|N|N|N|N|N|

U = urgent; N = non-urgent; C = unclear.

## Exact input and model output examples

### temporal_v1_audio_licence_49h

Receipt: `2027-01-10T15:30:00+02:00`. Subject: Museum audio licence.

To retain permission to use the museum audio guide, you must return the signed licence by 12 January 2027 at 16:30 (UTC+02:00).

Policy label: **non_urgent**. Qwen extraction+policy: **non_urgent**. GLiClass predictions for every seed are in the table above.

Extracted facts (measured model output):
```json
{
  "action_status": "required",
  "action_evidence": "you must return the signed licence",
  "deadline_at": "2027-01-12T16:30:00+02:00",
  "deadline_evidence": "by 12 January 2027 at 16:30 (UTC+02:00)",
  "explicit_immediate": false,
  "immediate_evidence": null,
  "contradictory": false,
  "received_at": "2027-01-10T15:30:00+02:00"
}
```

### temporal_v1_audio_licence_48h

Receipt: `2027-01-10T16:30:00+02:00`. Subject: Museum audio licence.

To retain permission to use the museum audio guide, you must return the signed licence by 12 January 2027 at 16:30 (UTC+02:00).

Policy label: **urgent**. Qwen extraction+policy: **urgent**. GLiClass predictions for every seed are in the table above.

Extracted facts (measured model output):
```json
{
  "action_status": "required",
  "action_evidence": "you must return the signed licence",
  "deadline_at": "2027-01-12T16:30:00+02:00",
  "deadline_evidence": "by 12 January 2027 at 16:30 (UTC+02:00)",
  "explicit_immediate": false,
  "immediate_evidence": null,
  "contradictory": false,
  "received_at": "2027-01-10T16:30:00+02:00"
}
```

### temporal_v1_audio_licence_missing_receipt

Receipt: `None`. Subject: Museum audio licence.

To retain permission to use the museum audio guide, you must return the signed licence by 12 January 2027 at 16:30 (UTC+02:00).

Policy label: **unclear**. Qwen extraction+policy: **unclear**. GLiClass predictions for every seed are in the table above.

Extracted facts (measured model output):
```json
{
  "action_status": "required",
  "action_evidence": "you must return the signed licence",
  "deadline_at": "2027-01-12T16:30:00+02:00",
  "deadline_evidence": "by 12 January 2027 at 16:30 (UTC+02:00)",
  "explicit_immediate": false,
  "immediate_evidence": null,
  "contradictory": false,
  "received_at": null
}
```

### temporal_v1_audio_licence_optional_decoy

Receipt: `2027-01-12T15:30:00+02:00`. Subject: Museum audio licence.

Urgent reminder: the optional museum audio guide survey closes on 12 January 2027 at 16:30 (UTC+02:00). Participation is entirely optional.

Policy label: **non_urgent**. Qwen extraction+policy: **non_urgent**. GLiClass predictions for every seed are in the table above.

Extracted facts (measured model output):
```json
{
  "action_status": "optional",
  "action_evidence": "Participation is entirely optional",
  "deadline_at": "2027-01-12T16:30:00+02:00",
  "deadline_evidence": "closes on 12 January 2027 at 16:30 (UTC+02:00)",
  "explicit_immediate": false,
  "immediate_evidence": null,
  "contradictory": false,
  "received_at": "2027-01-12T15:30:00+02:00"
}
```

### temporal_v1_mosaic_catalogue_optional_decoy

Receipt: `2027-01-12T15:30:00+02:00`. Subject: קטלוג תערוכת פסיפס.

דחוף: אפשר לענות על שאלון רשות בנוגע לקטלוג תערוכת הפסיפס עד 12 בינואר 2027 בשעה 16:30 (UTC+02:00). אי מילוי השאלון לא ישפיע על הכללת היצירה.

Policy label: **non_urgent**. Qwen extraction+policy: **urgent**. GLiClass predictions for every seed are in the table above.

Extracted facts (measured model output):
```json
{
  "action_status": "required",
  "action_evidence": "אפשר לענות על שאלון רשות בנוגע לקטלוג תערוכת הפסיפס עד 12 בינואר 2027",
  "deadline_at": "2027-01-12T16:30:00+02:00",
  "deadline_evidence": "עד 12 בינואר 2027 בשעה 16:30 (UTC+02:00)",
  "explicit_immediate": false,
  "immediate_evidence": null,
  "contradictory": false,
  "received_at": "2027-01-12T15:30:00+02:00"
}
```

The detailed examples cover a deadline boundary, missing receipt, an optional decoy, and the observed Qwen failure. Selection is explanatory and posthoc; the complete table prevents hiding other outcomes.

Rebuild with `python src/export_temporal_examples.py` when the saved diagnostic prediction files are available. The exported JSON/Markdown are readable without those local files. No training data or model parameters are changed by this export.

In the Hebrew optional-questionnaire failure, Qwen extracted `action_status=required` even though its quoted evidence says the questionnaire is optional. The policy then returned urgent for the short remaining time. This identifies an extraction error; it does not establish which internal feature caused the model to make it.
