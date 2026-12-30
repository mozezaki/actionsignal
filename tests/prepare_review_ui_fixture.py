"""Create isolated browser fixtures; resulting decisions are never human labels."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build_final_review import HTML


def main():
    folder=ROOT/'reports/final/ui_fixture'
    folder.mkdir(parents=True,exist_ok=True)
    rows=[dict(id=f'ui-fixture-{i}',text=text,subject=subject,received_at='2026-12-30T09:00:00Z',
               language=language,training_eligible=False,qa_flags=['TEST FIXTURE - NOT A HUMAN REVIEW'],
               proposed_label=None) for i,(subject,text,language) in enumerate([
        ('Fictional notice','Please confirm the fictional appointment by noon today.','en'),
        ('בדיקת ממשק','הבקשה התקבלה. אין צורך בפעולה נוספת.','he'),
        ('CSV punctuation','A fictional "quoted" notice, with a comma.\nSecond line for CSV testing.','en')],1)]
    source=folder/'source.jsonl'
    source.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    synthetic=folder/'synthetic.html'
    if synthetic.exists():raise ValueError('Preserve existing fixture; use a fresh folder')
    subprocess.run([sys.executable,str(ROOT/'src/build_synthetic_review.py'),'--data',str(source),'--out',str(synthetic)],check=True)
    text=synthetic.read_text(encoding='utf-8').replace("'actionsignal-synthetic-'","'actionsignal-ui-test-synthetic-'")
    text=text.replace('ActionSignal_Synthetic_Pilot_Decisions.csv','ActionSignal_UI_Synthetic_Fixture.csv')
    text=text.replace('<h1>','<h1>TEST FIXTURE - ')
    synthetic.write_text(text,encoding='utf-8')
    real=HTML.replace('__ROWS__',json.dumps(rows,ensure_ascii=False)).replace('__HASH__',hashlib.sha256(source.read_bytes()).hexdigest())
    real=real.replace("'actionsignal-final-'","'actionsignal-ui-test-real-'")
    real=real.replace('ActionSignal_Real_Review_Decisions.csv','ActionSignal_UI_Real_Fixture.csv').replace('<h1>','<h1>TEST FIXTURE - ')
    (folder/'real.html').write_text(real,encoding='utf-8')
    print('Created isolated synthetic and real UI fixtures; no actual review decisions changed.')


if __name__=='__main__':main()
