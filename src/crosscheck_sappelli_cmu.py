"""Cross-check MySQL annotation candidates against the newer cached CMU prefix."""
import hashlib
import json
import tarfile
from collections import Counter, defaultdict
from email.parser import BytesParser
from email import policy
from pathlib import Path
from audit_enron_real import archive_members, parse_message
from prepare_fresh_real_review import signature, linked
from prepare_public_real_privacy import prepare

ROOT=Path(__file__).resolve().parents[1]


def load(path):
    return [json.loads(s) for s in (ROOT/path).read_text(encoding='utf-8').splitlines() if s.strip()]


def main():
    out=ROOT/'data/external/sappelli_enron_audit_v1/cmu_crosscheck_v1'
    if out.exists():raise FileExistsError('Preserve prior cross-check')
    sqlpath='data/external/sappelli_enron_audit_v1/matched_v1/candidates.jsonl'
    source=load(sqlpath);by_message=defaultdict(list)
    for row in source:by_message[row['source_message_id']].append(row)
    archive=ROOT/'data/external/enron_real_audit_v1/cached_prefix_v1/archive_prefix.tar.gz'
    expected='7bcfb407e3bc32628698f14beff2b2131ffaa54c3633ed306a1b9a333f79b212'
    with archive.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=expected:raise ValueError('Prefix changed')
    matches=defaultdict(list);counts=Counter()
    with tarfile.open(archive,mode='r|gz') as tar:
        for member in archive_members(tar,True,counts):
            if not member.isfile():continue
            counts['members_seen']+=1
            if member.size>200000:counts['oversize_members_skipped']+=1;continue
            try:raw=tar.extractfile(member).read()
            except (EOFError,tarfile.ReadError):counts['truncated_member']=1;break
            header=BytesParser(policy=policy.default).parsebytes(raw,headersonly=True)
            message_id=str(header.get('Message-ID',''))
            if message_id not in by_message:continue
            counts['matching_archive_copies']+=1
            row=parse_message(raw,member.name)
            if row is None:counts['matching_copies_outside_parser_scope']+=1;continue
            row['source_message_id']=message_id
            for original in by_message[message_id]:matches[original['id']].append(row)
    # Read only for automated overlap matching. Never send these bodies to a model or display them.
    fresh=load('data/private/fresh_public_review_v1/source_records.jsonl')
    prior=load('data/external/enron_real_audit_v1/prefix_fit30.jsonl')
    screened=load('data/external/enron_real_audit_v1/cached_screen_v1/screening_candidates.jsonl')
    seenids={r['id'] for r in load('data/external/enron_real_audit_v1/development_exposure.jsonl')}
    prior += [r for r in screened if r['id'] in seenids]
    seen_owners={r['source_mailbox'] for r in prior}
    reserved_owners={r['source_mailbox'] for r in fresh if 'source_mailbox' in r}
    prior += load('data/private/development36_adjudicated_v1.jsonl')+load('data/private/final_review_round1.jsonl')+load('data/private/additional_real_ai_review_v1/reviewed.jsonl')
    reference=[signature(r) for r in prior+fresh]
    candidates=[];decisions=[];redactions=Counter();selected_signatures=[]
    for original in sorted(source,key=lambda r:r['source_mid']):
        copies=matches.get(original['id'],[]);reason=None
        if not copies:reason='no_eligible_cmu_copy_in_incomplete_prefix'
        elif any(signature(r)[0]!=signature(original)[0] for r in copies):reason='cross_release_body_difference'
        elif any(r['source_mailbox'] in seen_owners|reserved_owners for r in copies):reason='seen_or_reserved_mailbox'
        else:
            row=sorted(copies,key=lambda r:r['archive_member'])[0]
            sig=signature(row)
            if any(linked(sig,s) for s in reference):reason='prior_or_reserved_wording_family_link'
            elif any(linked(sig,s) for s in selected_signatures):reason='within_batch_wording_family_link'
        if reason:
            counts[reason]+=1;decisions.append(dict(source_id=original['id'],decision='hold',reason=reason));continue
        row=sorted(copies,key=lambda r:r['archive_member'])[0]
        revised,found=prepare(row);redactions.update(found)
        revised.update(source_annotation_id=original['id'],source_mid=original['source_mid'],
            source_selection=original['selection'],all_matching_cmu_copy_ids=sorted({r['id'] for r in copies}),
            label=None,annotation_status='awaiting_scope_and_human_review',human_approved=False,
            assistant_semantic_review=False,development_exposed=False,
            training_eligible=False,generation_input_allowed=False,public_release_approved=False)
        candidates.append(revised);selected_signatures.append(signature(row))
        decisions.append(dict(source_id=original['id'],decision='candidate_pending_review',cmu_id=row['id']))
    out.mkdir(parents=True)
    (out/'review_candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in candidates),encoding='utf-8')
    (out/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
    # Reserve every matching copy of selected families from later semantic development sampling.
    reservations=[dict(id=i,source_annotation_id=r['source_annotation_id'],status='reserved_pending_scope_and_human_review',
                       generation_input_allowed=False) for r in candidates for i in r['all_matching_cmu_copy_ids']]
    (out/'reservations.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in reservations))
    report=dict(stage='automated_cross_release_and_overlap_screen',source_candidate_rows=len(source),
        source_ids_with_eligible_cmu_copies=len(matches),review_candidates=len(candidates),reserved_cmu_copy_ids=len(reservations),
        counts=dict(counts),redactions=dict(redactions),cmu_prefix_sha256=expected,cmu_archive_complete=False,
        sql_candidate_sha256=hashlib.sha256((ROOT/sqlpath).read_bytes()).hexdigest(),
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        candidate_sha256=hashlib.sha256((out/'review_candidates.jsonl').read_bytes()).hexdigest(),
        accepted_urgency_labels=0,human_approved=0,receipt_times_verified=0,
        limitations=['Exact Message-ID plus normalized body agreement is not a semantic suitability judgment.',
            'Only the cached CMU prefix is searched; absence does not establish deletion or invalidity.',
            'All matching eligible-copy mailboxes are compared to known exposed/reserved mailboxes; missing copies may hide further links.',
            'Automated subject/body similarity is conservative but can miss semantic family overlap.',
            'Original nine private holdout bodies were not read; final split independence remains unverified.',
            'Automatic redaction does not clear names or all identifiers; manual privacy review required.',
            'Source immediate-reply annotations never become ActionSignal urgency labels.'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'results/sappelli_cmu_crosscheck.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
