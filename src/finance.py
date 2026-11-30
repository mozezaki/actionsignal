"""Finance-alert experiment utilities. Standard library except train()."""
import argparse, collections, csv, hashlib, html, json, os, re, statistics, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
LABELS = json.loads((ROOT / "config/labels.json").read_text(encoding="utf-8"))
def read_rows(path):
    path = Path(path)
    if path.suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
def save_json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
def save_rows(path, rows):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in rows), encoding="utf-8")
def csv_write(path, rows, fields):
    path=Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore")
        writer.writeheader(); writer.writerows(rows)
def norm(text): return " ".join(re.findall(r"\w+", text.lower()))
def words(text): return set(norm(text).split())
def validate(rows):
    problems=[]; ids=set(); texts={}; groups={}
    for i,r in enumerate(rows):
        for k in ("id","text","label","group_id","split","source","human_status"):
            if not isinstance(r.get(k),str) or not r[k].strip(): problems.append(f"row {i}: missing {k}")
        if r.get("label") not in LABELS: problems.append(f"row {i}: invalid label")
        if r.get("split") not in {"train","validation","test","challenge"}: problems.append(f"row {i}: invalid split")
        if r.get("human_status") not in {"pending","approved","rejected"}: problems.append(f"row {i}: invalid review state")
        if r.get("id") in ids: problems.append(f"row {i}: duplicate id")
        ids.add(r.get("id"))
        t=norm(r.get("text",""))
        if t in texts: problems.append(f"row {i}: duplicate text ({texts[t]})")
        texts[t]=r.get("id")
        group=r.get("group_id")
        if group in groups and groups[group]!=r.get("split"): problems.append(f"group leakage: {group}")
        groups[group]=r.get("split")
        if r.get("evidence_span") and r["evidence_span"] not in r.get("text",""): problems.append(f"row {i}: invalid evidence span")
    return problems
def eda(rows):
    issues=validate(rows); lengths=[len(r["text"].split()) for r in rows]
    near=[]
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            aa,bb=words(a["text"]),words(b["text"])
            score=len(aa&bb)/max(1,len(aa|bb))
            if score>=.65:
                near.append({"a":a["id"],"b":b["id"],"jaccard":round(score,3),"cross_split":a["split"]!=b["split"]})
    cross={}
    for label in LABELS:
        cross[label]=dict(collections.Counter(r.get("channel","unknown") for r in rows if r["label"]==label))
    return {"n":len(rows),"class_counts":dict(collections.Counter(r["label"] for r in rows)),
        "split_counts":dict(collections.Counter(r["split"] for r in rows)),
        "review_counts":dict(collections.Counter(r["human_status"] for r in rows)),
        "word_lengths":{"min":min(lengths,default=0),"median":statistics.median(lengths) if lengths else 0,"max":max(lengths,default=0)},
        "lengths":lengths,"label_by_channel":cross,"issues":issues,"near_duplicates":near,
        "limits":["No real-data realism comparison yet.","Word counts are not model-token counts.",
        "Jaccard is a screening heuristic, not a semantic-duplicate guarantee.",
        "Human label correctness is not established while review is pending.",
        "Check class-specific vocabulary and other shortcuts on the expanded batch."]}
def rule_predict(text):
    """Deliberately fixed first baseline. Order and negation errors are expected."""
    t=text.lower()
    patterns=[
        ("suspicious_activity",r"suspicious|unusual|verify|verification|unfamiliar"),
        ("refund_update",r"refund|chargeback|reimbursement|repayment"),
        ("price_increase",r"increas|rises|higher price|up from|rather than|revised rate"),
        ("failed_payment",r"failed|declined|unsuccessful|rejected|could not|did not go through"),
        ("low_balance",r"overdrawn|low.balance|below|balance.*cover|funds.*available"),
        ("subscription_renewal",r"renew|trial ends|subscription payment|membership payment.*scheduled"),
        ("promotion",r"offer|discount|save \d|coupon|bonus|half price"),
        ("routine_financial",r"payment|statement|invoice|receipt|transfer|paid|charge"),
    ]
    for label,pattern in patterns:
        if re.search(pattern,t): return label
    return "non_financial"
def metrics(gold,pred):
    if len(gold)!=len(pred): raise ValueError("Prediction count mismatch")
    per={}; matrix={a:{b:0 for b in LABELS} for a in LABELS}
    for a,b in zip(gold,pred): matrix[a][b]+=1
    for label in LABELS:
        tp=matrix[label][label]; support=sum(matrix[label].values())
        fp=sum(matrix[a][label] for a in LABELS if a!=label)
        fn=support-tp
        prec=tp/(tp+fp) if tp+fp else 0
        rec=tp/support if support else 0
        per[label]={"precision":prec,"recall":rec,"f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0,"support":support}
    return {"n":len(gold),"accuracy":sum(a==b for a,b in zip(gold,pred))/max(1,len(gold)),
        "macro_f1":sum(x["f1"] for x in per.values())/len(LABELS),"per_class":per,"confusion":matrix}
def evaluate(rows,predictor):
    start=time.perf_counter(); predictions=[predictor(r["text"]) for r in rows]
    elapsed=time.perf_counter()-start
    m=metrics([r["label"] for r in rows],predictions)
    m["elapsed_seconds"]=elapsed
    errors=[dict(r,prediction=p,analysis_status="pending_human_error_analysis") for r,p in zip(rows,predictions) if r["label"]!=p]
    return m,errors
def review_export(rows,path):
    queue=[dict(r,corrected_label=r["label"],decision="",realism="",evidence_span="",reviewer="",reason="") for r in rows]
    csv_write(path,queue,["id","split","label","text","corrected_label","decision","realism","evidence_span","reviewer","reason"])
def apply_reviews(rows,path):
    decisions=read_rows(path)
    known={r["id"] for r in rows}
    if len({r["id"] for r in decisions})!=len(decisions): raise ValueError("Duplicate review ids")
    if {r["id"] for r in decisions}-known: raise ValueError("Unknown review ids")
    byid={r["id"]:r for r in decisions}; output=[]
    for original in rows:
        row=dict(original); d=byid.get(row["id"],{})
        if not d.get("decision"): output.append(row); continue
        if d["decision"] not in {"accept","reject"}: raise ValueError("decision must be accept/reject")
        if not d.get("reviewer","").strip(): raise ValueError("Reviewer required")
        if d["decision"]=="accept":
            if d.get("corrected_label") not in LABELS: raise ValueError("Invalid corrected label")
            if d.get("realism")!="pass": raise ValueError("Accepted example requires realism=pass")
            if not d.get("evidence_span") or d["evidence_span"] not in row["text"]: raise ValueError("Literal evidence required")
            row["original_label"]=row["label"]; row["label"]=d["corrected_label"]
            row["human_status"]="approved"; row["evidence_span"]=d["evidence_span"]
        else: row["human_status"]="rejected"
        row["reviewer"]=d["reviewer"]; row["review_notes"]=d.get("reason","")
        output.append(row)
    return output
def manifest(train_rounds=10,val_rounds=3):
    prompt=(ROOT/"prompts/generate_v1.txt").read_text(encoding="utf-8")
    batches=[]
    for arm in ["generic","targeted"]:
        for j in range(train_rounds+val_rounds):
            split="train" if j<train_rounds else "validation"
            group=f"api_scenario_{j:03d}"
            specs=[{"id":f"{arm}_{j:03d}_{label}","label":label,"definition":LABELS[label]} for label in LABELS]
            attributes={"channel":["sms","email","app"][j%3],"tone":["formal","plain","concise"][j%3],
                "merchant":["Cedar","Harbor","Maple","Summit"][j%4],"amount":[12,25,48,73][j%4],
                "timing":["tomorrow","in three days","next month"][j%3]}
            batches.append({"batch_id":f"{arm}_{j:03d}","arm":arm,"group_id":group,"split":split,
                "attributes":attributes,"specs":specs,"system":prompt,
                "prompt_version":"generate-v1","prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest()})
    return batches
def parse_output(batch,content,model):
    obj=json.loads(content); msgs=obj["messages"]
    expected={s["id"]:s["label"] for s in batch["specs"]}
    if len(msgs)!=len(expected) or {x.get("id") for x in msgs}!=set(expected):
        raise ValueError("Output ids/count do not match specification")
    rows=[]
    for x in msgs:
        if x.get("label")!=expected[x["id"]]: raise ValueError("Generator changed intended label")
        if not isinstance(x.get("text"),str) or not 15<=len(x["text"].split())<=70: raise ValueError("Text outside requested word range")
        if not x.get("evidence_span") or x["evidence_span"] not in x["text"]: raise ValueError("Evidence missing or not literal")
        rows.append({**x,"group_id":batch["group_id"],"split":batch["split"],"arm":batch["arm"],
            "source":"api_synthetic","generator":model,"prompt_version":batch["prompt_version"],
            "prompt_sha256":batch["prompt_sha256"],"human_status":"pending","channel":batch["attributes"]["channel"]})
    issues=validate(rows)
    if issues: raise ValueError("; ".join(issues))
    return rows
def generate(args):
    batches=json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    key=os.environ.get("LLM_API_KEY")
    endpoint=os.environ.get("LLM_BASE_URL","https://openrouter.ai/api/v1").rstrip("/")
    model=os.environ.get("LLM_MODEL")
    if not model: raise ValueError("Set LLM_MODEL to a verified provider model ID.")
    parsed=urlparse(endpoint)
    local=parsed.hostname in {"localhost","127.0.0.1","::1"}
    if parsed.scheme!="https" and not local: raise ValueError("Remote endpoint must use HTTPS.")
    if not local and not key: raise ValueError("Set LLM_API_KEY locally. Do not paste keys into chat.")
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    count=0
    for batch in batches:
        if count>=args.max_requests: break
        directory=out/batch["batch_id"]; directory.mkdir(exist_ok=True)
        # Presence of a raw response prevents silent duplicate billing after a parsing failure.
        if (directory/"response.json").exists(): continue
        payload={"model":model,"temperature":0.7,"max_tokens":2200,
            "messages":[{"role":"system","content":batch["system"]},
            {"role":"user","content":json.dumps({k:batch[k] for k in ("arm","attributes","specs")})}]}
        save_json(directory/"request.json",payload); save_json(directory/"batch.json",batch)
        headers={"Content-Type":"application/json"}
        if key: headers["Authorization"]="Bearer "+key
        req=Request(endpoint+"/chat/completions",data=json.dumps(payload).encode(),headers=headers)
        with urlopen(req,timeout=90) as response: raw=json.load(response)
        save_json(directory/"response.json",raw); count+=1
        save_json(directory/"provenance.json",{"requested_model":model,"returned_model":raw.get("model"),
            "response_id":raw.get("id"),"usage":raw.get("usage"),"time_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
            "prompt_sha256":batch["prompt_sha256"],"endpoint":endpoint})
        try:
            rows=parse_output(batch,raw["choices"][0]["message"]["content"],raw.get("model") or model)
            save_rows(directory/"messages.jsonl",rows)
        except (KeyError,TypeError,ValueError) as e:
            save_json(directory/"rejected.json",{"reason":str(e)})
    print(f"Saved {count} raw responses. Human review remains required. No automatic retries.")
def train(args):
    # Import only here so validation and rules remain runnable without ML packages.
    try:
        import sklearn
        from sklearn.pipeline import Pipeline
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
    except ImportError as e: raise RuntimeError("Install requirements.txt or use notebooks/colab_baseline.ipynb.") from e
    rows=read_rows(args.data)
    issues=validate(rows)
    if issues: raise ValueError(issues)
    usable=[r for r in rows if r["human_status"]!="rejected"]
    if not args.allow_unreviewed and any(r["human_status"]!="approved" for r in usable):
        raise ValueError("Human review required. --allow-unreviewed is for smoke runs only.")
    train_rows=[r for r in usable if r["split"]=="train"]
    val=[r for r in usable if r["split"]=="validation"]
    if not train_rows or not val: raise ValueError("Need explicit train and validation rows")
    if {r["label"] for r in train_rows}!=set(LABELS) or {r["label"] for r in val}!=set(LABELS):
        raise ValueError("Both splits must cover all nine labels")
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    results=[]
    for c in [0.5,1.0,2.0]:
        model=Pipeline([("tfidf",TfidfVectorizer(ngram_range=(1,2),min_df=1,sublinear_tf=True)),
            ("classifier",LogisticRegression(C=c,max_iter=2000,random_state=42))])
        model.fit([r["text"] for r in train_rows],[r["label"] for r in train_rows])
        score,errors=evaluate(val,lambda t:str(model.predict([t])[0]))
        score.update({"model":"tfidf_logistic_regression","C":c,"seed":42,
            "evaluation":"synthetic_validation" if all(r["source"]!="real" for r in val) else "validation",
            "unreviewed_smoke":args.allow_unreviewed,"train_n":len(train_rows),"sklearn_version":sklearn.__version__,
            "data_sha256":hashlib.sha256(Path(args.data).read_bytes()).hexdigest()})
        results.append(score)
        csv_write(out/f"errors_C{c}.csv",errors,["id","text","label","prediction","analysis_status"])
    save_json(out/"metrics.json",results)
    print(json.dumps([{"C":r["C"],"macro_f1":r["macro_f1"]} for r in results],indent=2))
    print("Validation tuning results, not final test results.")

def collect(args):
    rows=[]
    for path in sorted(Path(args.source).glob("*/messages.jsonl")):
        rows.extend(r for r in read_rows(path) if r.get("arm")==args.arm)
    if not rows: raise ValueError("No accepted API outputs found for this arm")
    issues=validate(rows)
    if issues: raise ValueError(issues)
    destination=Path(args.out)
    queue=destination.with_suffix(".review.csv")
    if destination.exists() or queue.exists():
        raise ValueError("Use a new output filename to preserve prior review work")
    save_rows(destination,rows);review_export(rows,queue)
    print(f"Collected {len(rows)} pending messages; review {queue}")
def report(rows,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    e=eda(rows); save_json(out/"eda.json",e)
    val=[r for r in rows if r["split"]=="validation"]
    m,errors=evaluate(val,rule_predict)
    m.update({"model":"fixed_rules_v1","status":"UNREVIEWED_SYNTHETIC_SMOKE_ONLY",
        "data_sha256":hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()})
    save_json(out/"rules_metrics.json",m)
    csv_write(out/"rules_errors.csv",errors,["id","text","label","prediction","analysis_status"])
    review_export(rows,ROOT/"data/review_queue.csv") if not (ROOT/"data/review_queue.csv").exists() else None
    esc=html.escape
    counts="".join(f"<tr><td>{esc(l)}</td><td>{n}</td><td><meter min='0' max='{max(e['class_counts'].values())}' value='{n}'></meter></td></tr>" for l,n in e["class_counts"].items())
    error_html="".join(f"<tr><td>{esc(r['text'])}</td><td>{r['label']}</td><td>{r['prediction']}</td></tr>" for r in errors)
    content=f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Finance LLM pilot diagnostics</title>
<style>body{{max-width:1100px;margin:40px auto;font:17px Arial;line-height:1.5;color:#193345;padding:20px}}
h1,h2{{color:#007f78}}table{{border-collapse:collapse;width:100%;margin:20px 0}}td,th{{border:1px solid #ccd8dd;padding:10px;text-align:left}}.notice{{background:#fff2d1;padding:20px}}meter{{width:240px}}</style>
<h1>Finance LLM: first pilot diagnostics</h1>
<p class="notice"><b>Development smoke run only.</b> {e['n']} fictional ChatGPT-authored samples. No API batch, human-approved dataset, real test or trained model result yet. These scores only exercise the pipeline.</p>
<h2>Data inventory</h2><p>Splits: {esc(str(e['split_counts']))}. Review status: {esc(str(e['review_counts']))}.
Word lengths: {esc(str(e['word_lengths']))}. Schema issues: {len(e['issues'])}.</p>
<table><tr><th>Class</th><th>Count</th><th>Frequency</th></tr>{counts}</table>
<h2>What this EDA tells us</h2>
<p>Class balance is controlled, not evidence of inbox prevalence. All labels have the same channel schedule, reducing that metadata shortcut.
Near-duplicate candidates: {len(e['near_duplicates'])}. Cross-split candidates: {sum(x['cross_split'] for x in e['near_duplicates'])}.
Inspect these in eda.json before trusting a split. The pilot is small and short; realism and broader coverage remain unverified.</p>
<h2>Fixed rules: synthetic validation only</h2><p>n={m['n']}; accuracy={m['accuracy']:.3f}; macro-F1={m['macro_f1']:.3f}.
Rules receive only message text. They are not trained. Do not use this number to claim our approach works on real messages.</p>
<table><tr><th>Message</th><th>Provisional label</th><th>Prediction</th></tr>{error_html}</table>
<h2>Next decisions</h2><ol><li>Daniel reviews labels, evidence and realism in data/review_queue.csv.</li>
<li>Run a small logged API batch after setting up model access.</li><li>Run TF-IDF/logistic regression in Colab and inspect errors.</li>
<li>Collect an independent real-message development set before arguing that the targeted gap matters.</li></ol></html>"""
    (out/"pilot_report.html").write_text(content,encoding="utf-8")
    print(json.dumps({"n":e["n"],"issues":e["issues"],"rules_validation_n":m["n"],"rules_macro_f1":m["macro_f1"],"errors":len(errors)},indent=2))
def main():
    parser=argparse.ArgumentParser(description=__doc__); subs=parser.add_subparsers(dest="cmd",required=True)
    p=subs.add_parser("eda");p.add_argument("--data",default=str(ROOT/"data/pilot.jsonl"));p.add_argument("--out",default=str(ROOT/"reports/pilot"))
    p=subs.add_parser("manifest");p.add_argument("--out",default=str(ROOT/"data/generation_manifest.json"))
    p=subs.add_parser("generate");p.add_argument("--manifest",default=str(ROOT/"data/generation_manifest.json"));p.add_argument("--out",default=str(ROOT/"runs/api"));p.add_argument("--max-requests",type=int,default=2)
    p=subs.add_parser("review");p.add_argument("--data",default=str(ROOT/"data/pilot.jsonl"));p.add_argument("--review",default=str(ROOT/"data/review_queue.csv"));p.add_argument("--out",default=str(ROOT/"data/reviewed.jsonl"))
    p=subs.add_parser("train");p.add_argument("--data",default=str(ROOT/"data/reviewed.jsonl"));p.add_argument("--out",default=str(ROOT/"reports/trained_baseline"));p.add_argument("--allow-unreviewed",action="store_true")
    p=subs.add_parser("collect");p.add_argument("--source",default=str(ROOT/"runs/api"));p.add_argument("--arm",choices=["generic","targeted"],required=True);p.add_argument("--out",required=True)
    args=parser.parse_args()
    if args.cmd=="eda": report(read_rows(args.data),args.out)
    elif args.cmd=="manifest": save_json(args.out,manifest());print(args.out)
    elif args.cmd=="generate": generate(args)
    elif args.cmd=="review": save_rows(args.out,apply_reviews(read_rows(args.data),args.review))
    elif args.cmd=="train": train(args)
    elif args.cmd=="collect": collect(args)
if __name__=="__main__":
    try: main()
    except Exception as e:
        print(f"{type(e).__name__}: {e}",file=sys.stderr);sys.exit(1)

