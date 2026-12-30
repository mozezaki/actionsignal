"""120 authored training cases with varied absolute cutoffs, including the48h boundary."""
import hashlib
import json
from collections import Counter
from datetime import datetime,timedelta
from pathlib import Path
from action_policy import decide
from apply_ai_review import apply
from audit_final_families import normalize,shingles

ROOT=Path(__file__).resolve().parents[1]
# Each general group has three independently worded fictional tasks; all require action.
# The cutoff slot is removed only for the unclear example.
GENERAL={
200:[('תשלום לשיעור קבוצתי','יש להשלים את התשלום לשיעור הגיטרה הקבוצתי{cutoff} כדי לשמור על המקום שנרשם עבורך.'),
     ('אגרת חניה','נותרה אגרה לתשלום בבקשה לחניה בחניון. יש להסדיר את האגרה{cutoff} לצורך השלמת הבקשה.'),
     ('בירור יתרת הזמנה','נא לפנות לצוות החשבונות כדי לברר את היתרה עבור הזמנת הכדים ולוודא מה עליך לשלם.')],
201:[('Lane booking payment','Please settle the invoice for your reserved swimming lane{cutoff}. The payment is required to retain the booking.'),
     ('Workshop registration balance','The balance for your online workshop registration must be paid{cutoff}. Please complete the payment to finish registration.'),
     ('Delivery surcharge query','Please contact billing to confirm the delivery surcharge on your order. We need your confirmation before the final charge can be processed.')],
202:[('מדידת וילונות','יש לאשר את הביקור למדידת הווילונות{cutoff}. אישור ההגעה נדרש כדי להשאיר את הביקור ביומן.'),
     ('אישור ראיון עבודה','נא לאשר את ההגעה לראיון העבודה{cutoff}. עלינו לקבל את תשובתך כדי להשאיר את המועד שהוקצה לך.'),
     ('ביקור לבדיקת המזגן','נא ליצור קשר עם מתאמת השירות כדי להשלים את פרטי הביקור לבדיקת המזגן. נדרש תיאום איתך לפני קביעת הביקור.')],
203:[('Language assessment slot','Please confirm your language placement assessment{cutoff}. We require your reply to retain the assessment slot.'),
     ('Venue tour details','Please provide the visitor details for your wedding venue tour{cutoff}. The venue needs these details to complete the appointment arrangement.'),
     ('Camera cleaning appointment','Please contact the service desk to clarify the camera model for your sensor-cleaning appointment. We need this information to arrange the booking.')],
204:[('החזרת ציוד קמפינג','יש להחזיר את ציוד הקמפינג המושכר{cutoff}. נא למסור את הציוד בנקודת השירות כדי לסגור את ההשכרה.'),
     ('איסוף כרכי כתב עת','כרכי כתב העת שהזמנת מוכנים. יש לאסוף אותם{cutoff} לפני סיום תקופת האחסון שסוכמה להזמנה.'),
     ('מידות להתקנת המדף','נא לאשר את מידות המדף לפני שנוכל לקבוע את ההתקנה. צוות השירות צריך את האישור שלך כדי להכין את החלקים.')],
205:[('Sound stand return','Please return the rented sound stand{cutoff}. The equipment desk needs to receive it to close the rental.'),
     ('Helmet order collection','Your bicycle helmet order is ready for collection. Please collect it{cutoff}, before the agreed holding period expires.'),
     ('Dishwasher repair approval','Please approve the dishwasher repair estimate so the technician can order the replacement part. Your authorization is required before work continues.')],
206:[('עדכון כרטיס ספרייה','לשינוי השם בכרטיס הספרייה נדרשת חתימה על הטופס. נא להעביר את הטופס החתום{cutoff} כדי להשלים את השינוי.'),
     ('מסמך לבקשת פטור','לבקשת הפטור מאגרת החניה נדרש מסמך תומך. יש להגיש את המסמך{cutoff} כדי שהבקשה תיבדק.'),
     ('פרטי הרשמה לכנס','נא לפנות לצוות הרישום כדי להשלים שדה חסר בפרטי ההרשמה לכנס. לא נוכל להשלים את הרישום ללא הפרט הזה.')],
207:[('School club consent','Please submit the consent form for school club enrollment{cutoff}. The form is required to complete the enrollment.'),
     ('Conference reimbursement receipt','Please upload the receipt for your conference reimbursement{cutoff}. The reimbursement team needs it to process the claim.'),
     ('Photography permit description','Please contact the permit office to clarify the activity description in your photography permit application. The description must be resolved before review continues.')],
208:[('דוח סגירת משמרת','יש לשלוח את דוח סגירת המשמרת{cutoff}. הדוח שלך נדרש לצורך השלמת סיכום הפעילות של הצוות.'),
     ('חלוקת תפקידים','נא למלא את שאלון חלוקת התפקידים{cutoff}. נדרשת תשובה מכל חבר צוות כדי להשלים את החלוקה.'),
     ('הוצאה על האינטרנט בדירה','צריך את אישורך לחלוקת התשלום על האינטרנט בדירה. נא לעדכן את השותפים אם החלוקה המוצעת מקובלת עליך.')],
209:[('Rehearsal schedule approval','Please approve the rehearsal schedule{cutoff}. The coordinator needs your decision before sending the schedule to the participants.'),
     ('Team handbook comments','Please send the required comments on your section of the team handbook{cutoff}. We need your review to complete that section.'),
     ('Study group room choice','Please tell the study group which room you approve for the next session. Your decision is needed before the room can be reserved.')],
240:[('דמי סדנת תפירה','יש להסדיר את דמי ההשתתפות בסדנת התפירה{cutoff}. התשלום נדרש כדי לשמור על מקומך בקבוצה.'),
     ('יתרה להזמנת עציצים','נותרה יתרה לתשלום בהזמנת העציצים שלך. יש לשלם אותה{cutoff} כדי שנוכל להשלים את ההזמנה.'),
     ('רישום תשלום לצילום','יש לברר את פרטי התשלום שנרשם עבור שיעור הצילום. נא ליצור קשר עם המשרד כדי שנוכל להתאים אותו להזמנה שלך.')],
241:[('Museum course deposit','Please pay the deposit for the museum course{cutoff}. Your deposit is required to retain the course place.'),
     ('Storage shelf delivery balance','Please settle the remaining balance for your storage shelf delivery{cutoff}. Payment is required under the delivery agreement.'),
     ('Ferry fare clarification','Please contact the travel desk about the duplicate fare entry for your ferry booking. We need to clarify which payment should be retained.')],
242:[('הערכת שווי תכשיט','נא לאשר את הפגישה להערכת שווי התכשיט{cutoff}. האישור נדרש כדי לשמור עבורך את זמן הפגישה.'),
     ('פגישה לבחירת מסגרת','יש להעביר את הפרטים שהתבקשו לפגישה לבחירת מסגרת המשקפיים{cutoff}. הצוות זקוק להם כדי להכין את הפגישה.'),
     ('ביקור להפקדה בארכיון','נא ליצור קשר עם צוות הארכיון כדי לתאם את הביקור להפקדת הפריט. עלינו לברר איתך את פרטי ההפקדה לפני קביעת הביקור.')],
243:[('Shoe fitting confirmation','Please confirm your shoe fitting appointment{cutoff}. The fitting team needs your reply to retain the reserved appointment.'),
     ('Home energy survey access','Please provide the access details for your home energy survey{cutoff}. These details are required before the survey visit can be confirmed.'),
     ('Restoration consultation details','Please contact the conservator to clarify which ceramic item you will bring to the restoration consultation. This information is needed to arrange the appointment.')],
244:[('החזרת מתקני תצוגה','יש להחזיר את מתקני התצוגה שהושאלו לך{cutoff}. נא למסור אותם במחסן כדי שנוכל לסגור את ההשאלה.'),
     ('איסוף עבודת רקמה','עבודת הרקמה שהזמנת מוכנה. יש לאסוף אותה{cutoff} לפני סיום תקופת השמירה שנקבעה להזמנה.'),
     ('תיאום מסירת כיסאות','נא ליצור קשר עם צוות ההובלה כדי להשלים את פרטי המסירה של הכיסאות. נדרש אישור שלך לסידורי הגישה.')],
245:[('Moving blankets return','Please return the borrowed moving blankets{cutoff}. We need them back at the depot to complete the equipment handover.'),
     ('Telescope repair collection','Your repaired telescope is ready. Please collect it{cutoff}, before its agreed storage period ends.'),
     ('Soil delivery access','Please send the access instructions for your soil-bag delivery. Dispatch needs your instructions before arranging the drop-off.')],
246:[('אישור ביטוח לתערוכה','להשלמת הרישום לתערוכה יש להעביר את אישור הביטוח{cutoff}. המסמך נדרש כדי שנוכל לאשר את ההשתתפות.'),
     ('כתובת בבקשת סיוע','יש לעדכן את הכתובת בבקשת הסיוע{cutoff}. עליך להגיש את העדכון כדי שנוכל להמשיך בטיפול בבקשה.'),
     ('שם המבקש בטופס','נא לפנות למחלקת הרישוי כדי לברר את שם המבקש בטופס לאישור השיפוץ. צריך לתקן את הפרטים לפני המשך הבדיקה.')],
247:[('Archive copy consent','Please return the signed consent for the archive reproduction request{cutoff}. The consent is required before the copy can be prepared.'),
     ('Scholarship extension letter','Please submit the supporting letter for your scholarship extension{cutoff}. The letter is required for the extension review.'),
     ('Club registration category','Please contact the registration officer to confirm which membership category applies to your club registration. The category must be clarified before the registration is completed.')],
248:[('אישור סיכום הצוות','נדרש אישורך לסיכום העבודה של הצוות{cutoff}. נא לעבור על הסיכום ולהחזיר תשובה כדי שנוכל להפיץ את הגרסה המאושרת.'),
     ('רשימת מפתחות','יש להעביר את רשימת המפתחות שבאחריותך{cutoff}. הרשימה שלך נדרשת כדי להשלים את מסירת האחריות על המחסן.'),
     ('החלטה על הזמנה משותפת','צריך את החלטתך לגבי ההזמנה המשותפת של ציוד היצירה. נא לעדכן את הקבוצה אילו פריטים אתה מאשר להזמין.')],
249:[('Interview transcript review','Please send the required corrections to the interview transcript{cutoff}. The editor needs your review before completing the transcript.'),
     ('Neighborhood event checklist','Please complete your assigned part of the neighborhood event checklist{cutoff}. Your entries are needed to finalize the plan.'),
     ('Shared workspace layout','Please tell the workspace group whether you approve the proposed desk layout. Your approval is needed before the furniture is moved.')]
}
# One independently authored situation per targeted group; three cutoff variants share wording.
TARGETED={
200:('דמי השתתפות ביריד','יש להעביר את דמי ההשתתפות ביריד האומנים{cutoff} כדי לשמור על שטח התצוגה שנרשם עבורך.'),
201:('Telescope rental charge','Please settle the telescope rental charge{cutoff} to keep the equipment reservation. Your payment is required for the rental to proceed.'),
202:('ביקור לתכנון תאורה','נא לאשר את הביקור לתכנון התאורה{cutoff}. אישורך נדרש כדי להשאיר את הביקור ביומן של המתכננת.'),
203:('Language interview appointment','Please confirm your language interview appointment{cutoff}. Confirmation is required to retain the time allocated for your interview.'),
204:('איסוף שלט בהזמנה','השלט שהזמנת מוכן. יש לאסוף אותו{cutoff} לפני סיום תקופת האחסון שנקבעה להזמנה.'),
205:('Rental ladder return','Please return the rental ladder{cutoff}. The service depot needs to receive it to close the equipment rental.'),
206:('מסמך לרישום לחוג','לרישום לחוג הקרמיקה חסר מסמך חתום. יש להגיש את המסמך{cutoff} כדי להשלים את הרישום.'),
207:('Community archive registration','Please submit the required address declaration for your community archive registration{cutoff}. We need it before the registration can be completed.'),
208:('אישור עיצוב ההזמנה','נא להעביר את אישורך לעיצוב ההזמנה לאירוע{cutoff}. בלי אישורך לא ניתן להעביר את העיצוב להדפסה.'),
209:('Volunteer briefing review','Please send your required review of the volunteer briefing{cutoff}. The organizer needs your comments before issuing the briefing.'),
240:('יתרה לשירות אחסון','נותרה יתרה לתשלום עבור שירות אחסון האופניים. יש להסדיר אותה{cutoff} כדי להמשיך את השירות שהוזמן עבורך.'),
241:('Boat storage invoice','Please pay the invoice for your boat storage space{cutoff}. Payment is required to retain the allocated storage space.'),
242:('פגישה לבדיקת הדפסים','נא לאשר את הפגישה לבדיקת ההדפסים{cutoff}. צוות בית הדפוס צריך את האישור כדי לשמור את זמן הפגישה.'),
243:('Upholstery consultation booking','Please confirm your upholstery consultation booking{cutoff}. Your reply is required to keep the reserved consultation slot.'),
244:('החזרת עגלת נשיאה','יש להחזיר את עגלת הנשיאה שהושאלה לך{cutoff}. נא למסור אותה בנקודת השירות כדי לסגור את ההשאלה.'),
245:('Custom lampshade collection','Your custom lampshade is ready. Please collect it{cutoff}, before the agreed holding period ends.'),
246:('הצהרה לבקשת חדר','לבקשה לשימוש בחדר הלימוד נדרשת הצהרה חתומה. יש להעביר אותה{cutoff} כדי שנוכל להמשיך בטיפול בבקשה.'),
247:('Exhibition loan declaration','Please submit the signed declaration for your exhibition loan request{cutoff}. The declaration is needed before the request can be processed.'),
248:('אישור רשימת ציוד','נדרש אישורך לרשימת הציוד של צוות ההפקה{cutoff}. נא לבדוק את הרשימה ולשלוח את החלטתך לפני שנבצע את ההזמנה.'),
249:('Photo caption review','Please send your required review of the photo captions{cutoff}. The publishing team needs your corrections before finalizing the page.')
}
URGENT=[.5,2,6,12,24,36,47,47.75,48,48]
LATER=[48.25,49,50,60,72,96,120,144,168,192]

def main():
    out=ROOT/'data/synthetic/assistant_boundary_batch4_v1'
    if out.exists():raise FileExistsError(out)
    planpath=ROOT/'data/generated/final_v1/generation_specs.jsonl'
    plan={r['id']:r for r in map(json.loads,planpath.read_text().splitlines())}
    candidates=[];decisions=[]
    for arm in ['general','targeted']:
        for index in sorted(GENERAL):
            for j,label in enumerate(['urgent','non_urgent','unclear']):
                item_id=f'final_{arm}_{index:04d}_{label}';spec=plan[item_id]
                subject,template=GENERAL[index][j] if arm=='general' else TARGETED[index]
                hours=URGENT[index%10] if label=='urgent' else LATER[index%10] if label=='non_urgent' else None
                received=datetime.fromisoformat(spec['received_at']);deadline=received+timedelta(hours=hours) if hours else None
                if deadline and (deadline.year!=2027 or deadline.month!=1):raise ValueError('Date rendering requires January2027')
                cutoff=(f' עד {deadline.day} בינואר בשעה {deadline:%H:%M}' if spec['language']=='he' else f' by {deadline.day} January at {deadline:%H:%M}') if deadline else ''
                text=template.format(cutoff=cutoff)
                if not 40<=len(text)<=450:raise ValueError(item_id)
                if any('\u0590'<=c<='\u05ff' for c in text)!=(spec['language']=='he'):raise ValueError('Language mismatch')
                evidence=text.split('.')[0]+'.'
                facts=dict(action_status='required',received_at=spec['received_at'],deadline_at=deadline.isoformat() if deadline else None)
                if decide(facts)!=label:raise ValueError('Policy mismatch')
                candidates.append(dict(spec,subject=subject,text=text,evidence=evidence,label=None,proposed_label=label,
                    source_type='synthetic',generator='ChatGPT assistant',generator_revision='not_available',generator_seed=None,
                    generation_method='assistant_authored_varied_cutoff_instantiation',generation_status='generated',
                    annotation_status='proposed',training_eligible=False,authored_action_required=True,
                    authored_deadline_at=facts['deadline_at'],authored_hours_remaining=hours))
                note=f'Required action with absolute deadline {hours:g}h after receipt; policy threshold is inclusive at48h.' if hours else 'Required action/contact with no deadline or explicit immediate cue.'
                if arm=='targeted':note+=' Same situation across the three cutoff variants.'
                decisions.append(dict(id=item_id,label=label,decision='accept',note=note))
    raw=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in candidates).encode('utf-8')
    rows=apply(candidates,decisions,hashlib.sha256(raw).hexdigest(),True)
    prior=[]
    for name in ['final_assistant_reviewed_v1','briefed_reviewed_v1','assistant_expansion_batch2_v1','assistant_deadline_batch3_v1']:
        prior.extend(json.loads(s) for s in (ROOT/f'data/synthetic/{name}/reviewed.jsonl').read_text(encoding='utf-8').splitlines() if s.strip())
    if len({r['id'] for r in prior+rows})!=len(prior+rows) or len({normalize(r['text']) for r in prior+rows})!=len(prior+rows):raise ValueError('Exact duplicate ID/text')
    near=[]
    for i,row in enumerate(rows):
        a=shingles(normalize(row['text'],True))
        for other in prior+rows[:i]:
            if row['template_group']==other['template_group']:continue
            b=shingles(normalize(other['text'],True));score=2*len(a&b)/(len(a)+len(b))
            if score>=.85:near.append(dict(left=row['id'],right=other['id'],dice=score))
    if near:raise ValueError('Cross-family review required: '+json.dumps(near))
    balance={arm:{f:dict(Counter(r[f] for r in rows if r['arm']==arm)) for f in ['label','language','domain']} for arm in ['general','targeted']}
    if balance['general']!=balance['targeted']:raise ValueError('Unmatched arms')
    out.mkdir(parents=True);(out/'candidates.jsonl').write_bytes(raw)
    (out/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
    for name,values in [('reviewed',rows),('general',[r for r in rows if r['arm']=='general']),('targeted',[r for r in rows if r['arm']=='targeted'])]:
        (out/f'{name}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in values),encoding='utf-8')
    summary=dict(rows=120,accepted_training_rows=120,human_approved=0,reviewer_type='ai',balance=balance,
        cumulative_new_accepted_training_rows=312,exact_duplicate_bodies=0,cross_family_dice085_flags=0,
        urgent_hour_offsets=sorted(set(URGENT)),nonurgent_hour_offsets=LATER,
        policy_fact_agreements=120,exact48h_urgent_rows=sum(r['authored_hours_remaining']==48 for r in rows),
        specification_sha256=hashlib.sha256(planpath.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256(raw).hexdigest(),
        reviewed_sha256=hashlib.sha256((out/'reviewed.jsonl').read_bytes()).hexdigest(),
        decisions_sha256=hashlib.sha256((out/'decisions.json').read_bytes()).hexdigest(),
        limitations=['Non-blind assistant authoring/self-review; no independent human gold.',
                    'Policy agreement uses authored facts and does not validate a text extractor.',
                    'All receipts still occur at10:00 in the frozen plan; clock/timezone diversity remains limited.',
                    'Boundary labels follow the project48h policy, not a claim about natural human urgency judgments.',
                    'Related action templates recur; automated similarity checks do not prove semantic independence.',
                    'Training material only; no real or reserved evaluation rows read.'])
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'results/assistant_boundary_batch4_review.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
