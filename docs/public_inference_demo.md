# Public CPU inference demo

This path demonstrates the actual character TF-IDF baseline without private messages, checkpoints, a GPU, or a model download. It fits the two frozen 1,200-row synthetic arms and predicts a supplied notification. It is a demonstration, not an accuracy benchmark or a replacement for the neural comparisons.

Use Python 3.13. The local verification used Python 3.13.17 and scikit-learn 1.10.0. From the repository root in a fresh environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-baseline-lock.txt
.\.venv\Scripts\python.exe src/expand_synthetic_2400.py
.\.venv\Scripts\python.exe src/predict_notification.py --input data/examples/demo_notification.json
```

On Linux/macOS, use `.venv/bin/python` in place of the Windows executable. Synthetic preparation is deterministic and checks existing files; never count regenerated bundle copies as new data.

The bundled input is an explicitly authored demonstration, not a collected real notification:

```json
{
  "subject": "Payment confirmation",
  "text": "Your monthly membership payment was processed successfully. No action is required.",
  "received_at": "2027-01-01T10:00:00+02:00"
}
```

Observed locally: both arms returned `non_urgent`. The JSON output includes each arm's training hash, class scores and library version. Scores are not calibrated probabilities of correctness. The character model does not explicitly subtract dates. This one successful example is not evidence of general accuracy.

For another notification, make a local JSON file with `text`, optional `subject`, and optional `received_at`. Hebrew text is supported. Use `null` for an unknown receipt; do not invent a timestamp. Supplied timestamps require a timezone. Labels and training metadata are rejected as input fields. Use `--arm general` or `--arm targeted` to run only one arm; default `both` reports both without choosing the better-looking output.

The script does not echo or save the message, create a prediction file, access a mailbox, or read private evaluation data. It fits only the hash-checked public synthetic bundles. Keep any personal input JSON outside files intended for GitHub. A scikit-learn deprecation warning about `C` may appear; the frozen baseline setting is retained to match the experiments.

The complete GLiClass/Qwen results remain in the experiment documents. Their private evaluation messages and local checkpoints are not distributed through this demo. Public CI runs the example from a clean checkout; it verifies execution, not independent model quality.

Verified clean-checkout evidence: [workflow run 53159989036](https://github.com/mozezaki/actionsignal/actions/runs/53159989036), commit `3462642233d4efae101e58b4c989a3b2ec2fe2d7`. The workflow completed dependency installation, synthetic preparation/audits, tests, the authored CPU example, public aggregate checks and slide generation. This identifies the tested snapshot rather than implying that unseen future edits have already passed.
