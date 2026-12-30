"""Offline, blank-label review of synthetic candidates; preserve first-pass wording."""
import argparse
import hashlib
import json
from pathlib import Path
from build_final_review import HTML


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    raw = a.data.read_bytes()
    rows = [json.loads(line) for line in raw.decode('utf-8').splitlines() if line.strip()]
    if not rows or any(row.get('training_eligible') is not False for row in rows):
        raise ValueError('Expected unapproved synthetic candidates')
    page = HTML.replace('Real notification review', 'Synthetic pilot review').replace('Real-message review', 'Synthetic pilot review')
    start = page.index('<p>These are candidates')
    end = page.index('<p id="status">', start)
    instructions = '''<p>These are assistant-authored synthetic candidates, not real messages or approved training data. Judge each message at its receipt time. Proposed labels are not shown.</p>
<details open><summary>Review instructions</summary><p><b>Urgent:</b> required action within 48 hours or an explicit immediate/ASAP request. <b>Non-urgent:</b> optional, resolved, no required action, or clearly later than 48 hours. <b>Unclear:</b> the required action or its timing cannot be determined. The word “urgent” in a subject does not override a body saying no action is needed.</p>
<p>Select <b>Exclude</b> if wording is unnatural, contradictory, outside scope, or cannot be labeled reliably even as unclear. Explain the issue in the notes. Text is read-only so we can measure first-pass quality honestly; corrections will be a separate revision. Check the quality box for each included message.</p>
<p>Export at any point to save reviewed rows. The page makes no network requests. Browser autosave is best effort; export before closing.</p></details>'''
    page = page[:start] + instructions + page[end:]
    page = page.replace('id="body"', 'id="body" readonly').replace('id="subjectEdit"', 'id="subjectEdit" readonly')
    page = page.replace('Subject (edit to remove private details)', 'Subject (original wording)')
    page = page.replace('I checked redaction and preserved the full relevant context', 'I checked natural wording, timing and the selected label')
    page = page.replace('privacy_checked', 'quality_checked').replace('Confirm privacy/context', 'Confirm quality')
    page = page.replace('${r.id}', 'Candidate')  # Internal IDs contain proposed labels; keep them off the review UI.
    page = page.replace(' (UTC)', '').replace('ActionSignal_Real_Review_Decisions.csv', 'ActionSignal_Synthetic_Pilot_Decisions.csv')
    page = page.replace("'actionsignal-final-'", "'actionsignal-synthetic-'")
    page = page.replace('__ROWS__', json.dumps(rows, ensure_ascii=False).replace('<', '\\u003c'))
    page = page.replace('__HASH__', hashlib.sha256(raw).hexdigest())
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open('x', encoding='utf-8') as f:
        f.write(page)
    print(json.dumps({'review_candidates': len(rows), 'human_approved': 0}))


if __name__ == '__main__':
    main()
