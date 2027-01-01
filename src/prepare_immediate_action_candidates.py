"""Find new private real-message candidates; keywords never assign urgency labels."""
import argparse
import csv
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from audit_enron_real import normalized_key, parse_message
from audit_nus_real import country_allowed
from prepare_real_scale_pool import clean, digest, INDIA, load
from audit_real_scale_families import norm

ROOT = Path(__file__).resolve().parents[1]
IMMEDIATE = re.compile(r'\b(asap|a\.?s\.?a\.?p\.?|immediately|right now|right away|as soon as possible|urgent(?:ly)?)\b', re.I)
REQUEST = re.compile(r'\b(please|pls|plz|need|must|required|call|reply|respond|send|confirm|pay|submit|approve|check|help|contact|review)\b', re.I)
QUOTE = re.compile(r'(?im)^\s*(?:[-_]{2,}\s*(?:original|forwarded)\b|begin forwarded message|from:|on .+ wrote:|>{1,})')


def current_part(text):
    match = QUOTE.search(text)
    return text[:match.start()] if match else text


def priority(row):
    text = current_part(row['text'])
    # Subject and quoted history alone cannot qualify a candidate.
    if not IMMEDIATE.search(text) or not REQUEST.search(text):
        return 0
    return 2 if re.search(r'\b(asap|immediately|right now|right away|as soon as possible)\b', text, re.I) else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input-dir', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError('Preserve candidate runs')
    paths = [ROOT / p for p in [
        'data/private/real_scale_pool_v1/source_records.jsonl',
        'data/private/real_scale_pool_v1/candidates.jsonl',
        'data/private/msg_datasets_intake_20270101/enron_selected_source.jsonl',
        'data/private/fresh_public_review_v1/source_records.jsonl',
        'data/private/development36_adjudicated_v1.jsonl',
        'data/private/final_review_round1.jsonl',
        'data/private/additional_real_ai_review_v1/reviewed.jsonl',
        'data/private/dot_email_intake_v1/assistant_review_20270101/reviewed.jsonl']]
    for name in ['nus_real_audit_v1', 'enron_real_audit_v1']:
        paths.extend((ROOT / 'data/external' / name).glob('**/semantic_review*/reviewed.jsonl'))
    prior = [r for p in paths for r in load(p)]
    reserved = load(ROOT / 'data/private/fresh_public_review_v1/source_records.jsonl')
    blocked_nus = {r['source_contributor'] for r in reserved if r.get('source_contributor')}
    blocked_enron = {r['source_mailbox'] for r in reserved if r.get('source_mailbox')}
    known = {normalized_key(r['text']) for r in prior if r.get('text')}
    counters = Counter()
    candidates = []
    seen = set(known)

    def consider(row):
        key = normalized_key(row['text'])
        if key in seen:
            counters['duplicate_or_previous_body'] += 1
            return
        seen.add(key)
        score = priority(row)
        if not score:
            return
        row['selection_priority'] = score
        row['sampling_stratum'] = 'current_text_immediate_action_candidate'
        candidates.append(row)

    nus_path = ROOT / 'data/external/nus_real_audit_v1/source.zip'
    with zipfile.ZipFile(nus_path) as archive:
        root = ET.fromstring(archive.read(next(n for n in archive.namelist() if n.endswith('.xml'))))
    for number, message in enumerate(root.findall('message'), 1):
        counters['nus_scanned'] += 1
        text = message.findtext('text', '').strip()
        country = message.findtext('source/userProfile/country', '')
        group = message.findtext('source/userProfile/userID', 'unknown')
        if not country_allowed(country) or INDIA.search(text):
            counters['nus_country_or_content_excluded'] += 1
            continue
        if group in blocked_nus:
            counters['nus_reserved_group_excluded'] += 1
            continue
        if not 25 <= len(text) <= 1200:
            continue
        profile = message.find('messageProfile')
        consider(dict(id='nus_immediate_'+hashlib.sha256((str(number)+':'+normalized_key(text)).encode()).hexdigest()[:20],
                      original_source_id=message.get('id'), source_row=number, source='NUS English 2015 XML',
                      source_country=country, source_group='nus:'+group, source_contributor=group,
                      subject='', text=text, language='en_source_claim', source_sent_at=None,
                      source_message_time=profile.get('time') if profile is not None else None))
    print(json.dumps({'nus_keyword_candidates': len(candidates)}), flush=True)
    eligible = set()
    with (ROOT / 'data/private/msg_datasets_intake_20270101/enron_dispositions.csv').open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            if row['disposition'] == 'eligible_unreviewed':
                eligible.add(int(row['source_row']))
    csv.field_size_limit(64*1024*1024)
    csv_path = args.input_dir / 'emails.csv'
    with csv_path.open(encoding='utf-8-sig', newline='') as f:
        for number, item in enumerate(csv.DictReader(f), 1):
            counters['enron_csv_scanned'] += 1
            if number not in eligible:
                continue
            row = parse_message(item['message'].encode('utf-8'), 'maildir/'+item['file'].strip('/'))
            if row is None:
                continue
            if row['source_mailbox'] in blocked_enron or INDIA.search(row['text']):
                counters['enron_group_or_content_excluded'] += 1
                continue
            row.update(source='user_supplied_enron_csv', source_group='enron:'+row['source_mailbox'],
                       source_csv_row=number, language='en_source_claim')
            consider(row)
    candidates.sort(key=lambda r: (-r['selection_priority'], hashlib.sha256(('immediate-v1:'+r['id']).encode()).hexdigest()))
    print(json.dumps({'all_keyword_candidates':len(candidates)}), flush=True)
    selected = []
    sources = Counter()
    groups = Counter()
    redacted_seen = set()
    for row in candidates:
        source = row['source']
        cap = 100 if source == 'NUS English 2015 XML' else 200
        if sources[source] >= cap or groups[row['source_group']] >= 8:
            continue
        redacted = clean(row)
        key = norm(redacted['text'])
        if key in redacted_seen:
            continue
        redacted_seen.add(key)
        selected.append((row, redacted))
        sources[source] += 1
        groups[row['source_group']] += 1
    # Automated overlap comparison only. No protected reference text is printed.
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    reference = [clean(r)['text'] for r in prior if r.get('text')]
    texts = [r['text'] for _, r in selected] + reference
    count = len(selected)
    if count:
        x = TfidfVectorizer(analyzer='char_wb', ngram_range=(3,5)).fit_transform([norm(t) for t in texts])
        accepted = []
        for i in range(count):
            similarity = cosine_similarity(x[i], x, dense_output=False).tocoo()
            linked = {int(j) for j,v in zip(similarity.col, similarity.data) if v >= .90 and j != i}
            if any(j >= count or j < i for j in linked):
                counters['selected_similarity_deferred'] += 1
            else:
                accepted.append(selected[i])
        selected = accepted
    args.out.mkdir(parents=True)
    for name, data in [('source_records', [r for r,_ in selected]), ('selected', [r for _,r in selected])]:
        (args.out / (name+'.jsonl')).write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in data), encoding='utf-8')
    report = dict(rows=len(selected), candidate_sources=dict(Counter(r['source'] for _,r in selected)),
                  source_groups=len({r['source_group'] for _,r in selected}), counters=dict(counters),
                  all_keyword_candidates=len(candidates), selected_sha256=digest(args.out/'selected.jsonl'),
                  runner_sha256=digest(Path(__file__)), source_sha256={'nus':digest(nus_path),'enron_csv':digest(csv_path)},
                  labels_assigned=0, assistant_semantic_review=False, human_approved=0,
                  training_rows_added=0, final_test_rows_added=0, generation_input_allowed=False,
                  reserved_nine_read=False, reserved_sixty_semantic_review=False,
                  limitations=['Keyword-enriched candidates only, not urgent labels or representative prevalence.',
                               'Existing bodies, reserved source groups and approximate textual similarities excluded automatically.',
                               'One representative per approximate match does not certify semantic independence.',
                               'Receipt times remain unverified. Residual identifiers require private review.',
                               'No original or hypothetical timestamps invented; no source text used for synthetic generation.'])
    (args.out/'selection.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    (ROOT/'results/immediate_action_candidate_selection.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2),flush=True)


if __name__ == '__main__':
    main()
