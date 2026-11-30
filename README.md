# Finance alerts: targeted synthetic data
Research question: Does equal-size, targeted contrastive generation reduce confusion between renewal and price-increase alerts, and between failed and completed/resolved payments, compared with generic generation?

This is a student experiment, not financial advice or a production inbox service. Counterfactual augmentation is established research; the contribution being tested is its application to these specific event boundaries. Real-message evidence must first establish the gap.

## Current status (30 November 2026)
- Nine labels defined in [label handbook](docs/label_handbook.md).
- 54 fictional ChatGPT-authored pipeline fixtures; all await Daniel's review.
- EDA and fixed-rule baseline executed: 18 validation fixtures, 15 correct, macro-F1 0.8222. **Unreviewed synthetic smoke result only.**
- Logged local/OpenRouter generation, review import, leakage checks and TF-IDF/logistic-regression implementation prepared.
- No model API generation, trained classifier experiment, or real-data evaluation completed yet.
- GPU verified locally: RTX 5070 Ti, approximately 16 GB VRAM.
- Python ML dependency installation failed in the restricted workspace. Use the setup instructions or Colab notebook.
- Repository: https://github.com/mozezaki/finance-alert-synthetic-data. The starter includes automated integrity checks. Local staging/commit in the original Work Mode workspace is blocked by read-only Git metadata permissions; use a normal Git clone for local development.

## Start
Install Python 3.11+ if needed. From this directory in PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src/finance.py eda
```
EDA and tests use only Python's standard library. Open reports/pilot/pilot_report.html.
The optional [Colab notebook](notebooks/colab_baseline.ipynb) is a fallback for the linear baseline.

## Review before training
Open data/review_queue.csv in a spreadsheet. For every accepted row fill:
- decision: accept; realism: pass; corrected_label: one of the nine labels;
- evidence_span: an exact substring justifying the label;
- reviewer: your name; reason: explanation, especially for corrections.
Reject unclear/unrealistic rows with decision=reject and a reason. Do not approve automatically.
```powershell
python src/finance.py review
python src/finance.py train
```
The default trainer refuses unreviewed examples. Its three C settings are validation tuning, not final test results.

## Generate locally
Follow [local setup](docs/local_setup.md). First run only two requests, inspect raw outputs and review quality.
```powershell
$env:LLM_BASE_URL='http://localhost:11434/v1'
$env:LLM_MODEL='qwen2.5:7b'
python src/finance.py generate --max-requests 2
python src/finance.py collect --arm generic --out data/generated/generic_pilot.jsonl
```
Generation is sequential: the default manifest has all generic batches before targeted batches. The first two requests are a format/quality check, not a comparison. Review before continuing.
Raw outputs are stored under runs/api; rejected schema outputs are logged and not silently retried. Use a new output directory after changing a prompt. Record Ollama version and model digest alongside runs.
For each arm, collect to a new file, edit its .review.csv, then run:
```powershell
python src/finance.py review --data data/generated/generic_pilot.jsonl --review data/generated/generic_pilot.review.csv --out data/generated/generic_reviewed.jsonl
```
Do not compare the arms on their separate generated validation sets. The controlled comparison needs a shared independent validation set, matched accepted class counts, and a frozen test set; see docs/experiment.md.

## Midterm
[Three-week schedule](docs/three_week_plan.md) | [Evidence checklist](docs/midterm_checklist.md) | [Three-paper comparison](docs/related_work.md)

The main blocker is a credible independent evaluation corpus. Banking77 consists of customer intents and does not directly represent these nine provider-alert labels. No suitable public corpus has yet been verified. If real messages cannot be obtained with permission, narrow the claims to controlled synthetic robustness and discuss that limitation with the professor.

## Reproducibility and ownership
Keep related messages/templates in one split. Never generate from test examples. Keep model/prompt versions, raw responses, rejection counts, hashes and environment versions. Fix seeds for trained models; API generation may remain nondeterministic.
Daniel must personally review labels and explain TF-IDF, split leakage, metrics, generation and observed errors.
Private data, raw generation logs, credentials and virtual environments are ignored by Git.

