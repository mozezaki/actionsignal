"""Authored absolute-deadline training contrasts; no real input or model API claim."""
import hashlib
import json
from collections import Counter
from datetime import datetime,timedelta
from pathlib import Path
from apply_ai_review import apply
from audit_final_families import normalize,shingles

ROOT=Path(__file__).resolve().parents[1]
# Every urgent/non-urgent row requires action. Only deadline distance differs in targeted pairs.
# {due} is instantiated from the frozen receipt time (+24h or +144h); unclear rows omit timing.
GENERAL={
160:[('תשלום על אלבום','כדי שנוכל להדפיס את האלבום שהזמנת, יש להשלים את התשלום עד {due}. ההדפסה תתחיל לאחר קליטת התשלום.'),
     ('רכישת מדפי אחסון','נותרה יתרה לתשלום עבור מדפי האחסון שהזמנת. יש להעביר אותה עד {due}, בהתאם לתנאי ההזמנה.'),
     ('פרטי קבלה','כדי לתקן את הקבלה על דמי ההשתתפות ביריד, נא לפנות למשרד ולהשלים את פרטי החיוב הנכונים.')],
161:[('Camping deposit','Please pay the deposit for your campsite reservation by {due}. We need the deposit to keep the reservation in your name.'),
     ('Textbook order invoice','Payment for your language textbook order is required by {due}. Please settle the invoice by that date.'),
     ('Trip fare query','The fare for your choir trip needs clarification. Please contact the trip organizer to confirm the amount you are required to pay.')],
162:[('אישור פגישת תכנון','נא לאשר את ההגעה לפגישת התכנון עם האדריכלית עד {due}. האישור נדרש כדי לשמור את הזמן שהוקצה לך.'),
     ('פרטים לביקור המודד','לקראת ביקור המודד בנכס, יש לשלוח את פרטי הגישה עד {due}. נוכל להשלים את תיאום הביקור לאחר קבלתם.'),
     ('תיאום מפגש היכרות','כדי לקבוע את מפגש ההיכרות עם המדריכה, צריך לברר איתך כמה פרטים. נא ליצור קשר עם צוות התיאום.')],
163:[('Instrument assessment appointment','Please confirm the instrument assessment appointment by {due}. Your confirmation is required to keep the allocated appointment time.'),
     ('Tailoring consultation details','Please send the requested garment details for your tailoring consultation by {due}. We need them to prepare for your visit.'),
     ('Recording session arrangement','The booking team needs more details before arranging your recording session. Please contact the team to clarify the appointment requirements.')],
164:[('איסוף עבודת מסגור','התמונה שמסרת למסגור מוכנה. יש לאסוף אותה מהסדנה עד {due}, בהתאם לתקופת האחסון שסוכמה בהזמנה.'),
     ('החזרת ארגזי הובלה','יש להחזיר את ארגזי ההובלה הרב-פעמיים עד {due}. נא להביא אותם לנקודת ההחזרה כדי שנוכל לסגור את ההשאלה.'),
     ('אישור חלק חלופי','לצורך תיקון שואב האבק צריך להזמין חלק חלופי. נא לאשר את הצעת המחיר כדי שנוכל להמשיך בתיקון.')],
165:[('Laundry collection','Your laundry order is ready. Please collect it from the service counter by {due}, before its agreed storage period ends.'),
     ('Rental cart return','Please return the rented handcart to the equipment depot by {due}. The return is required to close your rental agreement.'),
     ('Delivery entrance query','We need to establish which entrance the courier should use for your delivery. Please contact dispatch with the access arrangements.')],
166:[('טופס השתתפות בתערוכה','לרישום שלך לתערוכה חסר טופס חתום. יש להעביר את הטופס עד {due} כדי שהרישום יושלם.'),
     ('מסמכים לבקשת חניה','להמשך הטיפול בבקשה לתו החניה נדרש מסמך נוסף. נא להגיש אותו עד {due}, כפי שנקבע לבקשה.'),
     ('פרטים בבקשת מלגה','יש אי התאמה בפרטי הלימודים שבבקשת המלגה. נא לפנות למדור המלגות כדי לברר אילו פרטים צריך לתקן.')],
167:[('Exhibition application signature','Your exhibition application needs a signed declaration. Please send the declaration by {due} so the application can be completed.'),
     ('Equipment permit attachment','Please submit the missing attachment for your equipment permit by {due}. The attachment is required for the permit review.'),
     ('Course transfer application','Your course transfer application needs clarification about the selected modules. Please contact student administration to resolve the selection.')],
168:[('הגהה לעלון','צריך לקבל את אישורך להגהה של העלון עד {due}. נא לעבור על העמודים ולשלוח תשובה כדי שנוכל להעביר אותם לדפוס.'),
     ('עדכון רשימת מתנדבים','יש להשלים את רשימת המתנדבים שבאחריותך עד {due}. נא להעביר את הרשימה המעודכנת לרכזת עד המועד הזה.'),
     ('חלוקת ציוד משותף','צריך את החלטתך לגבי חלוקת הציוד בחדר המשותף. נא לעדכן את שאר השותפים באיזו חלוקה אתה תומך.')],
169:[('Subtitle review handoff','Please send your review of the subtitle draft by {due}. The editor needs your required corrections before completing the handoff.'),
     ('Community stall roster','Please complete your section of the community stall roster by {due}. Your entry is required before the roster can be finalized.'),
     ('Shared workshop purchase','We need your approval before buying the replacement bench for the shared workshop. Please let the group know whether you approve the purchase.')]
}
TARGETED={
160:[('תשלום על שולחן ביריד','יש להשלים את התשלום עבור השכרת השולחן ביריד עד {due}. התשלום נדרש כדי לשמור את השולחן שהוזמן עבורך.'),
     ('תשלום על שולחן ביריד','יש להשלים את התשלום עבור השכרת השולחן ביריד עד {due}. התשלום נדרש כדי לשמור את השולחן שהוזמן עבורך.'),
     ('תשלום על שולחן ביריד','יש להשלים את התשלום עבור השכרת השולחן ביריד. נא לפנות לצוות ההרשמה כדי להסדיר את התשלום ולשמור את השולחן שהוזמן עבורך.')],
161:[('Locker rental charge','Please pay the locker rental charge by {due}. Payment is required to retain the locker reserved for your equipment.'),
     ('Locker rental charge','Please pay the locker rental charge by {due}. Payment is required to retain the locker reserved for your equipment.'),
     ('Locker rental charge','Please pay the locker rental charge to retain the locker reserved for your equipment. Contact the rental desk to arrange payment.')],
162:[('אישור ביקור המדידה','כדי לשמור את ביקור המדידה שנקבע בנכס, יש לאשר את פרטי הגישה עד {due}. האישור נדרש לפני שהמודד יוכל להגיע.'),
     ('אישור ביקור המדידה','כדי לשמור את ביקור המדידה שנקבע בנכס, יש לאשר את פרטי הגישה עד {due}. האישור נדרש לפני שהמודד יוכל להגיע.'),
     ('אישור ביקור המדידה','כדי לשמור את ביקור המדידה שנקבע בנכס, יש לאשר את פרטי הגישה. נא ליצור קשר עם המתאם כדי להשלים את האישור.')],
163:[('Instrument fitting appointment','Please confirm your attendance at the instrument fitting appointment by {due}. Confirmation is required to retain the reserved slot.'),
     ('Instrument fitting appointment','Please confirm your attendance at the instrument fitting appointment by {due}. Confirmation is required to retain the reserved slot.'),
     ('Instrument fitting appointment','Please confirm your attendance at the instrument fitting appointment. Contact the fitting team to arrange the required confirmation.')],
164:[('החזרת מכונת הניקוי','יש להחזיר את מכונת הניקוי המושכרת עד {due}. ההחזרה בנקודת השירות נדרשת כדי לסיים את ההשכרה.'),
     ('החזרת מכונת הניקוי','יש להחזיר את מכונת הניקוי המושכרת עד {due}. ההחזרה בנקודת השירות נדרשת כדי לסיים את ההשכרה.'),
     ('החזרת מכונת הניקוי','יש להחזיר את מכונת הניקוי המושכרת לנקודת השירות. נא ליצור קשר עם הצוות כדי לתאם את ההחזרה ולסיים את ההשכרה.')],
165:[('Framed print collection','Please collect your framed print from the workshop by {due}. Collection is required before the agreed storage period ends.'),
     ('Framed print collection','Please collect your framed print from the workshop by {due}. Collection is required before the agreed storage period ends.'),
     ('Framed print collection','Your framed print is ready and needs to be collected from the workshop. Please contact the workshop to arrange collection.')],
166:[('הצהרה לבקשת דוכן','להשלמת הבקשה להפעלת דוכן נדרשת הצהרה חתומה. יש להגיש אותה עד {due} כדי שנוכל להמשיך בבדיקת הבקשה.'),
     ('הצהרה לבקשת דוכן','להשלמת הבקשה להפעלת דוכן נדרשת הצהרה חתומה. יש להגיש אותה עד {due} כדי שנוכל להמשיך בבדיקת הבקשה.'),
     ('הצהרה לבקשת דוכן','להשלמת הבקשה להפעלת דוכן נדרשת הצהרה חתומה. נא לפנות לצוות הרישוי כדי להסדיר את הגשת ההצהרה.')],
167:[('Archive access application','Please submit the signed declaration for your archive access application by {due}. The declaration is required for processing to continue.'),
     ('Archive access application','Please submit the signed declaration for your archive access application by {due}. The declaration is required for processing to continue.'),
     ('Archive access application','Please submit the signed declaration for your archive access application. Contact the archive office to arrange the required submission.')],
168:[('אישור קובץ התרגום','נדרש אישורך לקובץ התרגום עד {due}. נא לבדוק את הגרסה שנשלחה ולהעביר את האישור לפני מסירת הקובץ ללקוח.'),
     ('אישור קובץ התרגום','נדרש אישורך לקובץ התרגום עד {due}. נא לבדוק את הגרסה שנשלחה ולהעביר את האישור לפני מסירת הקובץ ללקוח.'),
     ('אישור קובץ התרגום','נדרש אישורך לקובץ התרגום לפני מסירתו ללקוח. נא ליצור קשר עם רכזת הפרויקט כדי להסדיר את בדיקת הגרסה והאישור.')],
169:[('Newsletter artwork approval','Please approve the newsletter artwork by {due}. Your approval is required before the artwork can be sent to the printer.'),
     ('Newsletter artwork approval','Please approve the newsletter artwork by {due}. Your approval is required before the artwork can be sent to the printer.'),
     ('Newsletter artwork approval','Your approval is required before the newsletter artwork can be sent to the printer. Please contact the editor to arrange the approval.')]
}

def main():
    out=ROOT/'data/synthetic/assistant_deadline_batch3_v1'
    if out.exists():raise FileExistsError(out)
    planpath=ROOT/'data/generated/final_v1/generation_specs.jsonl'
    plan={r['id']:r for r in map(json.loads,planpath.read_text().splitlines())}
    candidates=[];decisions=[]
    for arm,groups in [('general',GENERAL),('targeted',TARGETED)]:
        for index,entries in groups.items():
            for label,(subject,template) in zip(['urgent','non_urgent','unclear'],entries):
                item_id=f'final_{arm}_{index:04d}_{label}';spec=plan[item_id]
                received=datetime.fromisoformat(spec['received_at']);hours={'urgent':24,'non_urgent':144,'unclear':None}[label]
                deadline=received+timedelta(hours=hours) if hours else None
                if deadline and (deadline.year!=2027 or deadline.month!=1):raise ValueError('Unexpected date')
                due=(f'{deadline.day} בינואר בשעה 10:00' if spec['language']=='he' else f'{deadline.day} January at 10 am') if deadline else ''
                text=template.format(due=due)
                if not 40<=len(text)<=450 or ('{due}' in template)!=(deadline is not None):raise ValueError(item_id)
                if any('\u0590'<=c<='\u05ff' for c in text)!=(spec['language']=='he'):raise ValueError('Language mismatch')
                evidence=text.split('.')[0]+'.'
                note=f'Required action; explicit absolute deadline {hours}h after verified synthetic receipt.' if hours else 'Required action/contact, but no action deadline or explicit immediate cue.'
                if arm=='targeted' and hours:note+=' Urgent/non-urgent pair changes only the deadline date.'
                candidates.append(dict(spec,subject=subject,text=text,evidence=evidence,label=None,proposed_label=label,
                    source_type='synthetic',generator='ChatGPT assistant',generator_revision='not_available',generator_seed=None,
                    generation_method='assistant_authored_absolute_date_instantiation',generation_status='generated',
                    annotation_status='proposed',training_eligible=False,authored_action_required=True,
                    authored_deadline_at=deadline.isoformat() if deadline else None,authored_hours_remaining=hours))
                decisions.append(dict(id=item_id,label=label,decision='accept',note=note))
    raw=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in candidates).encode('utf-8')
    rows=apply(candidates,decisions,hashlib.sha256(raw).hexdigest(),True)
    prior=[]
    for name in ['final_assistant_reviewed_v1','briefed_reviewed_v1','assistant_expansion_batch2_v1']:
        prior.extend(json.loads(s) for s in (ROOT/f'data/synthetic/{name}/reviewed.jsonl').read_text(encoding='utf-8').splitlines() if s.strip())
    if len({r['id'] for r in prior+rows})!=len(prior+rows) or len({normalize(r['text']) for r in prior+rows})!=len(prior+rows):raise ValueError('Exact duplicate ID/text')
    near=[]
    for i,row in enumerate(rows):
        a=shingles(normalize(row['text'],True))
        for other in prior+rows[:i]:
            if row['template_group']==other['template_group']:continue
            b=shingles(normalize(other['text'],True));score=2*len(a&b)/(len(a)+len(b))
            if score>=.85:near.append(dict(left=row['id'],right=other['id'],dice=score))
    if near:raise ValueError('Review cross-family similarities: '+json.dumps(near))
    balance={arm:{f:dict(Counter(r[f] for r in rows if r['arm']==arm)) for f in ['label','language','domain']} for arm in ['general','targeted']}
    if balance['general']!=balance['targeted']:raise ValueError('Unmatched arms')
    out.mkdir(parents=True)
    (out/'candidates.jsonl').write_bytes(raw)
    (out/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
    for name,values in [('reviewed',rows),('general',[r for r in rows if r['arm']=='general']),('targeted',[r for r in rows if r['arm']=='targeted'])]:
        (out/f'{name}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in values),encoding='utf-8')
    summary=dict(rows=60,accepted_training_rows=60,human_approved=0,reviewer_type='ai',balance=balance,
        cumulative_new_accepted_training_rows=192,exact_duplicate_bodies=0,cross_family_dice085_flags=0,
        explicit_required_action_rows=60,deadline_hours={'urgent':24,'non_urgent':144,'unclear':None},
        specification_sha256=hashlib.sha256(planpath.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256(raw).hexdigest(),
        reviewed_sha256=hashlib.sha256((out/'reviewed.jsonl').read_bytes()).hexdigest(),
        decisions_sha256=hashlib.sha256((out/'decisions.json').read_bytes()).hexdigest(),
        limitations=['Authored and non-blind self-reviewed by the assistant; not independent human gold.',
                    'Dates are deterministic instantiations; no model API log or reproducible assistant revision is claimed.',
                    'All explicit deadlines here are24h or144h; boundary cases and wider temporal coverage remain needed.',
                    'Targeted siblings share wording intentionally and must stay together in future splits.',
                    'No real or reserved evaluation message is read; these rows are training only.'])
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'results/assistant_deadline_batch3_review.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
