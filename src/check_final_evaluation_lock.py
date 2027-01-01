"""Validate recorded final-evaluation gates; never infer approvals from AI annotations."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

LABELS={'urgent','non_urgent','unclear'}
GATES=('human_review_complete','policy_resolved','privacy_audit_complete','family_audit_complete',
       'receipt_audit_complete','model_and_prompt_lock_complete')


def validate_evaluation_rows(rows, *, split, forbidden_groups):
    if not rows:raise ValueError('empty_evaluation_split')
    ids=set();groups=set()
    for row in rows:
        if not isinstance(row.get('id'),str) or not row['id'] or row['id'] in ids:
            raise ValueError('missing_or_duplicate_id')
        ids.add(row['id'])
        if not isinstance(row.get('text'),str) or not row['text'].strip():raise ValueError('message_text_required')
        if row.get('label') not in LABELS:raise ValueError('invalid_human_label')
        if row.get('reviewer_type')!='human' or row.get('human_label_provided') is not True:
            raise ValueError('human_label_required')
        if any(not isinstance(row.get(k),str) or not row[k].strip() for k in ['reviewer','review_note']):
            raise ValueError('review_provenance_required')
        for field in ['privacy_checked','family_audit_passed','scope_audit_passed','receipt_audit_passed','evaluation_approved']:
            if row.get(field) is not True:raise ValueError('recorded_audit_approval_required:'+field)
        for field in ['independent_test_hold','development_exposed','training_eligible','generation_input_allowed']:
            if row.get(field) is not False:raise ValueError('unresolved_hold_or_exposure:'+field)
        if row.get('split')!=split:raise ValueError('wrong_split')
        if row.get('content_origin')!='real':raise ValueError('real_content_required')
        if row.get('context_origin')!='observed_or_unknown':raise ValueError('simulated_context_forbidden')
        receipt=row.get('received_at')
        if receipt is None or receipt=='':
            if row.get('receipt_time_verified') is not False:raise ValueError('unknown_receipt_claimed_verified')
        else:
            if not isinstance(receipt,str) or row.get('receipt_time_verified') is not True or not row.get('receipt_evidence_ref'):
                raise ValueError('verified_receipt_evidence_required')
            try:
                parsed=datetime.fromisoformat(receipt.replace('Z','+00:00'))
                if parsed.tzinfo is None:raise ValueError()
            except ValueError:raise ValueError('invalid_or_unzoned_receipt') from None
        group=row.get('split_group')
        if not isinstance(group,str) or not group:raise ValueError('confirmed_split_group_required')
        if group in forbidden_groups:raise ValueError('group_overlap_with_exposed_or_other_split')
        groups.add(group)
    return ids,groups


def checked_artifact(root, descriptor):
    relative=descriptor.get('path');expected=descriptor.get('sha256')
    if not isinstance(relative,str) or not re.fullmatch(r'[0-9a-f]{64}',str(expected)):
        raise ValueError('artifact_path_and_real_hash_required')
    path=(root/relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root.resolve()):
        raise ValueError('artifact_outside_project')
    if not path.is_file():raise ValueError('artifact_missing')
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('artifact_hash_mismatch')
    return raw


def validate_lock(manifest, root):
    if manifest.get('schema_version')!=1 or manifest.get('status')!='locked':
        raise ValueError('final_data_lock_not_complete')
    if any(manifest.get('gates',{}).get(key) is not True for key in GATES):
        raise ValueError('required_gates_pending')
    if manifest.get('evaluation_scope') not in {'independent_final','exploratory_human_reviewed'}:
        raise ValueError('explicit_evaluation_scope_required')
    # A gate statement alone is insufficient: require actual audit/config/policy artifacts.
    required={'human_review','policy','privacy_audit','family_audit','receipt_audit','model_prompt_lock',
              'training_manifest','exposed_group_ledger'}
    artifacts=manifest.get('artifacts',{})
    if not required.issubset(artifacts):raise ValueError('audit_artifacts_missing')
    raw={name:checked_artifact(root,descriptor) for name,descriptor in artifacts.items()}
    ledger=json.loads(raw['exposed_group_ledger'])
    forbidden=set(ledger['training_groups'])|set(ledger['development_groups'])
    if any(not isinstance(g,str) or not g for g in forbidden):raise ValueError('invalid_group_ledger')
    splits=manifest.get('evaluation_splits',{})
    if 'test' not in splits or set(splits)-{'validation','test'}:raise ValueError('invalid_evaluation_splits')
    all_ids=set();summary={}
    for name in ['validation','test']:
        if name not in splits:continue
        descriptor=splits[name]
        rows=[json.loads(line) for line in checked_artifact(root,descriptor).decode('utf-8').splitlines() if line.strip()]
        if descriptor.get('rows')!=len(rows):raise ValueError('split_count_mismatch')
        ids,groups=validate_evaluation_rows(rows,split=name,forbidden_groups=forbidden)
        if ids&all_ids:raise ValueError('row_overlap_between_splits')
        all_ids.update(ids);forbidden.update(groups)
        summary[name]=dict(rows=len(rows),groups=len(groups),labels={label:sum(r['label']==label for r in rows) for label in sorted(LABELS)})
    if manifest['evaluation_scope']=='independent_final':
        if not manifest.get('independence_audit_ref'):raise ValueError('independence_evidence_required')
        if manifest['independence_audit_ref'] not in artifacts:raise ValueError('independence_artifact_missing')
        if summary.get('validation',{}).get('rows',0)<50 or summary['test']['rows']<100:
            raise ValueError('original_sample_targets_unmet_use_exploratory_scope')
        if min(summary['test']['labels'].values())<25:
            raise ValueError('original_class_targets_unmet_use_exploratory_scope')
    return dict(status='recorded_lock_checks_passed',evaluation_scope=manifest['evaluation_scope'],splits=summary,
                semantic_independence_certified_by_this_script=False,models_executed=0)


def main():
    p=argparse.ArgumentParser();p.add_argument('--manifest',type=Path,required=True);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args=p.parse_args()
    try:
        if not args.manifest.exists():raise ValueError('final_manifest_missing')
        result=validate_lock(json.loads(args.manifest.read_text(encoding='utf-8')),args.root)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print(json.dumps({'status':'blocked','reason':str(exc),'models_executed':0}));raise SystemExit(2)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
