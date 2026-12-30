"""Explicit assistant review and Hebrew adaptation of the twelve local drafts."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from apply_ai_review import apply

ROOT=Path(__file__).resolve().parents[1]
# Authored review decisions after reading all twelve v2 drafts. Never human gold.
REVISIONS={
 'final_general_0001_non_urgent':('Appliance Payment Reminder',
  'An installment payment for your appliance is due by 8 January at noon. Please make sure the payment reaches us by that date.',
  'due by 8 January at noon','Remove classification-style receipt commentary and unsupported promptness cue; deadline146h after receipt.'),
 'final_targeted_0001_urgent':('Payment Due for Pottery Studio Rental',
  'The community pottery studio rental fee is due by 3 January at noon. Please make the payment by this date to maintain access to studio facilities.',
  'due by 3 January at noon','Use the same wording as the non-urgent contrast except its deadline;26h after receipt.'),
 'final_targeted_0001_unclear':('Payment Due for Pottery Studio Rental',
  'The community pottery studio rental fee is due. Please make the payment to maintain access to studio facilities.',
  'The community pottery studio rental fee is due.','Remove explicit missing-deadline commentary and added intention-confirmation task; retain required payment with unspecified timing.'),
 'final_general_0012_urgent':('אישור התור לתספורת',
  'כדי לשמור על התור שלך לתספורת, צריך לאשר הגעה עד היום בשעה 18:00. ללא אישור עד אז, התור יבוטל.',
  'צריך לאשר הגעה עד היום בשעה 18:00','Hebrew adaptation; remove contradictory already-confirmed framing and added immediate cue. Required confirmation within8h.'),
 'final_general_0012_non_urgent':('התור לצילומי פספורט אושר',
  'התור שלך לצילומי פספורט אושר ונשמר עבורך. אין צורך להשיב להודעה או לבצע פעולה נוספת כרגע.',
  'אין צורך להשיב להודעה או לבצע פעולה נוספת כרגע','Hebrew adaptation preserving confirmed booking and no action.'),
 'final_general_0012_unclear':('בירור פרטי התור למוסך',
  'אנחנו צריכים לברר כמה פרטים לגבי התור שלך לטיפול ברכב. נא ליצור קשר עם המוסך כדי שנוכל להסדיר את פרטי ההזמנה.',
  'נא ליצור קשר עם המוסך','Hebrew adaptation; remove explicit no-deadline/no-immediate-action commentary. Contact requested without timing.'),
 'final_targeted_0012_urgent':('אישור ההגעה לצילומי הפורטרט',
  'כדי לשמור על ההזמנה שלך לצילומי פורטרט בסטודיו, יש לאשר הגעה עד היום בשעה 14:00. ללא אישור, ההזמנה עלולה להתבטל.',
  'יש לאשר הגעה עד היום בשעה 14:00','Hebrew adaptation; required confirmation within4h.'),
 'final_targeted_0012_non_urgent':('שאלון העדפות לצילומי הפורטרט',
  'ההזמנה שלך לצילומי פורטרט בסטודיו כבר מאושרת. אפשר למלא שאלון העדפות תאורה עד היום בשעה 14:00, אך זה לא חובה. ההזמנה תישאר בתוקף גם בלי למלא אותו.',
  'אך זה לא חובה','Hebrew adaptation; same portrait session, explicitly optional form and unaffected booking despite near deadline.'),
 'final_targeted_0012_unclear':('בירור לגבי צילומי הפורטרט',
  'יש כמה פרטים שצריך לברר לגבי ההזמנה שלך לצילומי פורטרט. נא ליצור קשר עם הסטודיו כדי שנוכל להסדיר אותם.',
  'נא ליצור קשר עם הסטודיו','Hebrew adaptation; unresolved booking details require contact, timing unspecified.')}
ACCEPT_NOTES={
 'final_general_0001_urgent':'Required library payment by18:00 today,8h after receipt. Access consequence is consistent with retaining access.',
 'final_general_0001_unclear':'Refund destination clarification requires contact with no deadline or explicit immediate cue.',
 'final_targeted_0001_non_urgent':'Required studio fee by8January noon,146h after receipt; preserve this wording as the contrast base.'}


def main():
    source=ROOT/'runs/api/briefed_translation_pilot_v2/drafts.jsonl'
    out=ROOT/'data/synthetic/briefed_reviewed_v1'
    if out.exists():raise FileExistsError(out)
    raw=source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!='857926bef307af98f84fc82492571fbe08451d88e9f7bb886bf247fd1118816a':
        raise ValueError('These explicit decisions apply only to the reviewed draft snapshot; review changed drafts again')
    drafts=[json.loads(s) for s in raw.decode('utf-8').splitlines() if s.strip()]
    if len(drafts)!=12 or {r['id'] for r in drafts}!=set(REVISIONS)|set(ACCEPT_NOTES):raise ValueError('Expected all twelve drafts')
    decisions=[]
    for r in drafts:
        d=dict(id=r['id'],label=r['requested_label'],decision='accept',note=ACCEPT_NOTES.get(r['id'],''))
        if r['id'] in REVISIONS:
            subject,text,evidence,note=REVISIONS[r['id']]
            d.update(decision='revise',subject=subject,text=text,evidence=evidence,note=note)
        decisions.append(d)
    rows=apply(drafts,decisions,hashlib.sha256(raw).hexdigest(),True)
    prior=[json.loads(s) for s in (ROOT/'data/synthetic/final_assistant_reviewed_v1/reviewed.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
    prior_ids={r['id'] for r in prior};keys={' '.join(r['text'].casefold().split()) for r in prior}
    for r in rows:
        r['language']=r['target_language'];r['translation_required']=False
        r['translation_method']='assistant_Hebrew_adaptation_of_local_English_draft' if r['language']=='he' else 'not_translated'
        r['generator_draft_language']='en'
        if r['id'] in prior_ids:raise ValueError('Repeated training ID')
        key=' '.join(r['text'].casefold().split())
        if key in keys:raise ValueError('Exact duplicate against existing accepted pilot')
        keys.add(key)
        if not 40<=len(r['text'])<=450 or r['evidence'] not in r['text']:raise ValueError('Final structural failure')
        if r['language']=='he' and not any('\u0590'<=c<='\u05ff' for c in r['text']):raise ValueError('Hebrew absent')
    summary=dict(reviewed_rows=12,accepted_training_rows=12,human_approved=0,reviewer_type='ai',
                 unchanged_English_rows=3,revised_or_adapted_rows=9,Hebrew_adaptations=6,
                 source_sha256=hashlib.sha256(raw).hexdigest(),
                 by_arm={a:dict(Counter(r['label'] for r in rows if r['arm']==a)) for a in ['general','targeted']},
                 languages=dict(Counter(r['language'] for r in rows)),
                 exact_duplicates_against_existing60=0,cumulative_new_accepted_training_rows=72,
                 limitations=['Assistant authored briefs and reviewed outputs; review is non-blind and not independent.',
                              'Hebrew rows are assistant adaptations of English synthetic drafts, not native-real Hebrew.',
                              'Method differs from the earlier assistant-authored60; preserve method strata in comparisons.',
                              'Only two domains represented in this added pilot; cumulative domain balance is not final-target balance.',
                              'Structural success did not imply semantic quality; unattended mass generation remains unsuitable.'])
    out.mkdir(parents=True)
    (out/'drafts.jsonl').write_bytes(raw)
    (out/'decisions.json').write_text(json.dumps(decisions,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'reviewed.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    for arm in ['general','targeted']:
        (out/f'{arm}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows if r['arm']==arm),encoding='utf-8')
    summary['reviewed_sha256']=hashlib.sha256((out/'reviewed.jsonl').read_bytes()).hexdigest()
    summary['decisions_sha256']=hashlib.sha256((out/'decisions.json').read_bytes()).hexdigest()
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'results/briefed_generation_pilot_review.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
