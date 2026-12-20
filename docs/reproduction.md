# Running the current project

Python 3.13 was used; exact observed versions are in results/environment.json. Install the classifier dependency in a fresh environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/check_public_artifacts.py
```

The checks require only the standard library. For model training, supply your own approved evaluation JSONL with all three classes. Each row requires id, text, template_group, source_type, reviewer, label and annotation_status=approved. Subject and received_at should be included. Keep private data under ignored data/private/.

```powershell
python src/train_urgency.py --train data/synthetic/reviewed_pilot/general.jsonl --eval data/private/your_approved_eval.jsonl --out local_results/general.json
python src/train_urgency.py --train data/synthetic/reviewed_pilot/targeted.jsonl --eval data/private/your_approved_eval.jsonl --out local_results/targeted.json
```

Original AI-reviewed training requires explicit --allow-ai-reviewed-synthetic. It never relaxes evaluation approval requirements. Choose a new output path for each run. Do not reuse held-out data for iterative tuning.

Optional local Ollama baseline (install/start Ollama and obtain qwen2.5:7b separately):

```powershell
python src/run_ollama_baseline.py --data data/private/your_approved_eval.jsonl --model qwen2.5:7b --prompt-file prompts/urgency_decision_rules_v2.txt --run runs/your_unique_run --out local_results/qwen.json
```

Raw local runs contain input messages; never commit them. The tool rejects cloud-backed models. Private evaluation text is withheld, so external users can verify aggregate arithmetic, inspect synthetic training data and rerun on their own data, but cannot exactly reproduce our private development scores from this public repository alone. Frozen aggregate scores are in results/summary.json; public dataset metadata sanitization preserves actual model inputs and labels.
