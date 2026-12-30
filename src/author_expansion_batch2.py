"""Sixty explicitly authored/reviewed synthetic rows; not a model API generation log."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from apply_ai_review import apply
from audit_final_families import normalize,shingles

ROOT=Path(__file__).resolve().parents[1]
# Entries are subject, message, literal evidence, explicit semantic review note.
# All situations are fictional. No real-message source is loaded by this script.
GENERAL={
100:[
 ('חשבונית לתשלום','התשלום עבור הזמנת הדלק לא הושלם. כדי שההזמנה תישאר בתוקף, יש להסדיר את החשבונית עד היום בשעה 18:00.','יש להסדיר את החשבונית עד היום בשעה 18:00','Required payment within8h of10:00 receipt.'),
 ('החזר כספי בוצע','ההחזר על ביטול ההזמנה הועבר לאמצעי התשלום שלך. הוא עשוי להופיע בחשבון בתוך שלושה ימי עסקים; אין צורך לפנות אלינו.','אין צורך לפנות אלינו','Refund completed; settlement waiting time is not a recipient action deadline.'),
 ('בירור חיוב חניה','קיבלנו את הפנייה שלך לגבי חיוב החניה. כדי שנוכל לבדוק אותה, נא ליצור קשר עם מחלקת הגבייה ולהשלים את פרטי הפנייה.','נא ליצור קשר עם מחלקת הגבייה','Required contact/details; no action deadline or immediate cue.')],
101:[
 ('Gym payment update','Your gym installment was declined. Please pay the outstanding amount by 8 pm today so your entry access remains active.','Please pay the outstanding amount by 8 pm today','Required payment within10h.'),
 ('Warranty plan payment','The next payment for your appliance warranty is scheduled for seven days from now and will be collected automatically. You do not need to make a separate payment.','You do not need to make a separate payment','Automatic future collection; no recipient action.'),
 ('Invoice amount query','The total on your invoice does not match the order record. Please contact our accounts team so we can confirm the correct amount with you.','Please contact our accounts team','Contact required, but completion timing unspecified.')],
102:[
 ('אישור שיעור הנהיגה','כדי לשמור את שיעור הנהיגה שנקבע לך, צריך לאשר הגעה עד היום בשעה 15:00. ללא אישור עד אז, השעה תוצע לתלמיד אחר.','צריך לאשר הגעה עד היום בשעה 15:00','Required appointment confirmation within5h.'),
 ('התור נקלט','התור לבדיקת השמיעה נקלט במערכת. זו הודעת אישור בלבד, ואין צורך להשיב או לשלוח מסמכים נוספים כרגע.','אין צורך להשיב או לשלוח מסמכים נוספים כרגע','Administrative appointment confirmation only; no clinical interpretation.'),
 ('תיאום ביקור בדירה','נשמח להשלים איתך את פרטי הביקור בדירה. נא ליצור קשר עם מתאם הביקורים כדי לברר את שעת ההגעה ואת נקודת המפגש.','נא ליצור קשר עם מתאם הביקורים','Coordination requested, appointment time/deadline not supplied.')],
103:[
 ('Bike fitting confirmation','Please confirm your bike fitting appointment by 4 pm today. We need your confirmation to keep the reserved slot.','confirm your bike fitting appointment by 4 pm today','Mandatory confirmation within6h.'),
 ('Dental appointment booked','Your routine dental appointment for next month is booked. This message confirms the reservation; there is nothing you need to send or confirm now.','there is nothing you need to send or confirm now','Booking information only, no clinical advice or required action.'),
 ('Advising appointment details','We need to clarify the details of your university advising appointment. Please contact the advising office to arrange the next step.','Please contact the advising office','Requested contact has no timing information.')],
104:[
 ('הזמנת הדפוס מוכנה','ההדפסות שהזמנת מוכנות. יש לאסוף אותן עד היום בשעה 18:00, לפני העברת ההזמנות שלא נאספו למחסן הסגור.','יש לאסוף אותן עד היום בשעה 18:00','Required collection within8h; concrete cutoff.'),
 ('הנתב החלופי נשלח','הנתב החלופי יצא מהמחסן ונמצא בדרך אליך. ההודעה נועדה לעדכן על המשלוח בלבד, ואין צורך להשיב לה.','אין צורך להשיב לה','Shipment status only; no action.'),
 ('הצעת מחיר לתיקון','הצעת המחיר לתיקון מכונת הכביסה מוכנה. נדרש אישורך לפני שנוכל להזמין את החלק ולהמשיך בעבודה.','נדרש אישורך','Approval required; no approval deadline.')],
105:[
 ('Furniture delivery access','For your furniture delivery to go ahead, please confirm the building access arrangements by 3 pm today. We cannot finalize the delivery without your reply.','confirm the building access arrangements by 3 pm today','Required reply within5h.'),
 ('Connection restored','Your internet connection has been restored after the service interruption. No reset or reply is needed; this is a service update only.','No reset or reply is needed','Resolved service issue; no action.'),
 ('Parcel recipient details','We need to check the recipient name on your parcel before arranging delivery. Please contact the delivery desk to confirm the details.','Please contact the delivery desk','Contact required to resolve delivery details; deadline absent.')],
106:[
 ('השלמת בקשה להנחה','לבקשת ההנחה לסטודנט חסר אישור מגורים. יש לצרף את האישור עד היום בשעה 13:00 כדי שהבקשה תיכלל בבדיקה הקרובה.','יש לצרף את האישור עד היום בשעה 13:00','Required administrative document within3h.'),
 ('עדכון תשלום שנתי','התשלום השנתי נקלט והיתרה לתקופה זו נסגרה. אפשר לשמור את ההודעה לתיעוד; אין צורך לבצע תשלום נוסף.','אין צורך לבצע תשלום נוסף','Paid balance resolved; optional record keeping only.'),
 ('פרטי הבקשה לרישיון','נמצאה אי התאמה בין פרטי העסק בבקשה לרישיון לבין המסמך שצורף. נא לפנות למחלקת הרישוי לצורך בירור ותיקון הפרטים.','נא לפנות למחלקת הרישוי','Administrative correction requested without timing.')],
107:[
 ('Volunteer badge signature','Your volunteer badge application is missing a signature. Please sign the form by 3 pm today so it can be included in this processing batch.','Please sign the form by 3 pm today','Required signature within5h.'),
 ('Address change completed','Your address change has been recorded successfully. The updated address will be used for future correspondence; no further action is required.','no further action is required','Completed administrative change.'),
 ('Reimbursement application query','A bank-details field in your university reimbursement application needs clarification. Please contact the reimbursement team so the application can proceed.','Please contact the reimbursement team','Clarification required; no deadline supplied.')],
108:[
 ('אישור השתתפות בסיור','אנחנו סוגרים את רשימת העובדים לסיור השטח. ההשתתפות שלך נדרשת, ויש לאשר הגעה עד היום בשעה 18:00 כדי שנוכל להשלים את הסידורים.','יש לאשר הגעה עד היום בשעה 18:00','Required work-event confirmation within8h.'),
 ('תמונות מהגינה','תודה על העזרה בגינה המשותפת. התמונות יצאו נהדר, ורצינו לשתף אותך בתוצאה. אין צורך לעשות שום דבר נוסף.','אין צורך לעשות שום דבר נוסף','Ordinary personal thank-you; no task.'),
 ('אישור הוצאה משותפת','קיבלנו הצעת מחיר לתיקון המקרר בדירה. צריך את האישור שלך לחלוקת ההוצאה לפני שנזמין את התיקון.','צריך את האישור שלך','Required shared-expense approval, no decision deadline.')],
109:[
 ('Courtyard access','The movers are waiting outside with the shared cupboard. Please open the courtyard gate now so they can bring it inside.','Please open the courtyard gate now','Explicit immediate required action.'),
 ('Reading group summary','Here is the summary from our reading group discussion. It is for your reference, and you do not need to reply or prepare anything.','you do not need to reply or prepare anything','Informational personal message.'),
 ('Committee budget approval','The committee needs your approval of the proposed budget before placing the order. Please let us know whether you approve the revised amount.','needs your approval','Required approval with no deadline.')]
}
TARGETED={
100:[
 ('עדכון תשלום לבריכה','התשלום החודשי לבריכה לא נקלט. יש להסדיר אותו עד היום בשעה 16:00 כדי לשמור על אפשרות הכניסה.','יש להסדיר אותו עד היום בשעה 16:00','Required pool membership payment within6h.'),
 ('עדכון תשלום לבריכה','התשלום החודשי לבריכה נקלט בהצלחה ואפשרות הכניסה נשמרה. אין צורך לשלם שוב או לפנות למשרד.','אין צורך לשלם שוב או לפנות למשרד','Same pool payment resolved; no action.'),
 ('עדכון תשלום לבריכה','יש בעיה ברישום התשלום החודשי לבריכה. נא ליצור קשר עם המשרד כדי לברר אם נדרש ממך תשלום נוסף.','נא ליצור קשר עם המשרד','Same payment issue; payment requirement unresolved and contact timing absent.')],
101:[
 ('Rehearsal room invoice','The invoice for your shared rehearsal room is unpaid. Please settle it by noon today to keep the room reservation.','Please settle it by noon today','Required fee within2h.'),
 ('Rehearsal room invoice','The invoice for your shared rehearsal room has been paid and the reservation is confirmed. You do not need to send another payment.','You do not need to send another payment','Same invoice paid; no action.'),
 ('Rehearsal room invoice','There is a query about the invoice for your shared rehearsal room. Please contact the booking team to establish whether any balance remains payable.','Please contact the booking team','Same invoice: obligation unresolved, contact has no deadline.')],
102:[
 ('ביקור לכיוון הפסנתר','כדי להשאיר את הביקור לכיוון הפסנתר ביומן, יש לאשר את סידורי הכניסה עד היום בשעה 14:00. בלי האישור לא ניתן לקיים את הביקור שנקבע.','יש לאשר את סידורי הכניסה עד היום בשעה 14:00','Required access confirmation within4h.'),
 ('ביקור לכיוון הפסנתר','סידורי הכניסה לביקור לכיוון הפסנתר אושרו והביקור נשאר ביומן. אין צורך לשלוח אישור נוסף.','אין צורך לשלוח אישור נוסף','Same visit confirmed; action completed.'),
 ('ביקור לכיוון הפסנתר','צריך לברר את סידורי הכניסה לביקור לכיוון הפסנתר. נא ליצור קשר עם המתאם כדי להשלים את הפרטים לפני שנוכל לסגור את התיאום.','נא ליצור קשר עם המתאם','Same visit access requires coordination; appointment/action time omitted.')],
103:[
 ('Optician fitting form','We need the completed fitting form for your optician appointment by 5 pm today. Please send it by then so the reserved appointment can go ahead.','by 5 pm today','Required appointment form within7h; administrative, not clinical advice.'),
 ('Optician fitting form','We have received the completed fitting form for your optician appointment. The appointment is confirmed, and no further form or reply is needed.','no further form or reply is needed','Same form received; no action.'),
 ('Optician fitting form','We need to clarify which fitting form applies to your optician appointment. Please contact reception to find out what you need to provide.','Please contact reception','Same appointment paperwork unclear; requested contact has no timing.')],
104:[
 ('הספר הכרוך מוכן','הספר שמסרת לכריכה מוכן לאיסוף. יש לאסוף אותו עד היום בשעה 19:00, לפני סיום תקופת האחסון שנקבעה להזמנה.','יש לאסוף אותו עד היום בשעה 19:00','Required collection within9h.'),
 ('הספר הכרוך נמסר','האיסוף של הספר שמסרת לכריכה הושלם וההזמנה נסגרה. ההודעה היא אישור מסירה בלבד; אין צורך להגיע שוב.','אין צורך להגיע שוב','Same book collected; no action.'),
 ('הספר הכרוך מוכן','הספר שמסרת לכריכה מוכן. נא ליצור קשר עם בית המלאכה כדי לתאם את האיסוף ולברר את סידורי המסירה.','נא ליצור קשר עם בית המלאכה','Same collection requires coordination; deadline not given.')],
105:[
 ('Projector return','Please return the rented projector by 2 pm tomorrow. The equipment desk must receive it by that time to close your rental.','return the rented projector by 2 pm tomorrow','Required return within28h of10:00 receipt.'),
 ('Projector return','The equipment desk has received the rented projector and closed your rental. No further return visit or confirmation is needed.','No further return visit or confirmation is needed','Same rental returned and closed.'),
 ('Projector return','The rented projector needs to be returned. Please contact the equipment desk to arrange the return location and handover.','The rented projector needs to be returned','Same required return, without a return deadline.')],
106:[
 ('אישור שימוש באולם','לבקשה שלך לשימוש באולם הקהילתי חסרה חתימה. יש להשלים אותה עד היום בשעה 17:00 כדי שהבקשה תועבר לאישור.','יש להשלים אותה עד היום בשעה 17:00','Required signature within7h.'),
 ('אישור שימוש באולם','החתימה לבקשה לשימוש באולם הקהילתי התקבלה והבקשה הועברה לאישור. אין צורך לחתום או לשלוח מסמך נוסף כרגע.','אין צורך לחתום או לשלוח מסמך נוסף כרגע','Same application signature received; pending processing is not required recipient action.'),
 ('אישור שימוש באולם','צריך לברר את פרטי החתימה בבקשה שלך לשימוש באולם הקהילתי. נא לפנות לרכז האולם כדי לבדוק מה יש להשלים.','נא לפנות לרכז האולם','Same application requires clarification; no timing information.')],
107:[
 ('Bursary application signature','Your student bursary application is missing a signature. Please provide the signed page by 10 am tomorrow so the application remains in this review round.','by 10 am tomorrow','Required signature within24h.'),
 ('Bursary application signature','The signed page for your student bursary application has been received. Your application is in the review round; no replacement page is required.','no replacement page is required','Same required page already received.'),
 ('Bursary application signature','We need to check the signature page for your student bursary application. Please contact the bursary office to clarify which version should be supplied.','Please contact the bursary office','Same page issue requires contact; deadline absent.')],
108:[
 ('החזרת מפתח לחדר החזרות','יש להחזיר את המפתח לחדר החזרות לאחראי עד היום בשעה 20:00. המפתח נדרש למסירה לקבוצה הבאה, ולכן צריך להשלים את ההחזרה עד אז.','יש להחזיר את המפתח לחדר החזרות לאחראי עד היום בשעה 20:00','Required key return within10h.'),
 ('החזרת מפתח לחדר החזרות','המפתח לחדר החזרות הוחזר לאחראי והמסירה לקבוצה הבאה מסודרת. אין צורך להגיע או לאשר שוב את ההחזרה.','אין צורך להגיע או לאשר שוב את ההחזרה','Same key returned, resolved handover.'),
 ('החזרת מפתח לחדר החזרות','צריך להסדיר את החזרת המפתח לחדר החזרות. נא לדבר עם האחראי כדי לתאם למי להעביר אותו ואיפה לבצע את המסירה.','צריך להסדיר את החזרת המפתח','Same key return required, no handover deadline.')],
109:[
 ('Page proof approval','We need your approval of the page proofs by 2 pm today before the print order can be released. Please send your decision by that time.','your approval of the page proofs by 2 pm today','Required work approval within4h.'),
 ('Page proof approval','The page proofs are already approved for printing. You may send optional style comments by 2 pm today, but no reply is required and printing will proceed without one.','no reply is required and printing will proceed without one','Same proofs approved; optional comments despite near cutoff.'),
 ('Page proof approval','We need to clarify the approval status of the page proofs. Please contact the editor to establish whether any changes or approval are still needed from you.','Please contact the editor','Same proof approval unresolved; no contact deadline.')]
}

def main():
    out=ROOT/'data/synthetic/assistant_expansion_batch2_v1'
    if out.exists():raise FileExistsError(out)
    planpath=ROOT/'data/generated/final_v1/generation_specs.jsonl'
    plan={r['id']:r for r in map(json.loads,planpath.read_text().splitlines())}
    candidates=[];decisions=[]
    for arm,groups in [('general',GENERAL),('targeted',TARGETED)]:
        for group,entries in groups.items():
            for label,(subject,text,evidence,note) in zip(['urgent','non_urgent','unclear'],entries):
                item_id=f'final_{arm}_{group:04d}_{label}';spec=plan[item_id]
                if len(entries)!=3 or not 40<=len(text)<=450 or evidence not in text:raise ValueError(item_id)
                if (any('\u0590'<=c<='\u05ff' for c in text))!=(spec['language']=='he'):raise ValueError('Language mismatch')
                candidates.append(dict(spec,subject=subject,text=text,evidence=evidence,label=None,
                    proposed_label=label,source_type='synthetic',generator='ChatGPT assistant',
                    generator_revision='not_available',generator_seed=None,
                    generation_method='assistant_authored_from_specifications',generation_status='generated',
                    annotation_status='proposed',training_eligible=False))
                decisions.append(dict(id=item_id,label=label,decision='accept',note=note))
    raw=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in candidates).encode('utf-8')
    rows=apply(candidates,decisions,hashlib.sha256(raw).hexdigest(),True)
    prior=[]
    for name in ['final_assistant_reviewed_v1','briefed_reviewed_v1']:
        prior.extend(json.loads(s) for s in (ROOT/f'data/synthetic/{name}/reviewed.jsonl').read_text(encoding='utf-8').splitlines() if s.strip())
    if len({r['id'] for r in prior+rows})!=len(prior+rows):raise ValueError('Duplicate ID')
    if len({normalize(r['text']) for r in prior+rows})!=len(prior+rows):raise ValueError('Exact duplicate body')
    near=[]
    for i,row in enumerate(rows):
        a=shingles(normalize(row['text'],True))
        for other in prior+rows[:i]:
            if row['template_group']==other['template_group']:continue
            b=shingles(normalize(other['text'],True));score=2*len(a&b)/(len(a)+len(b))
            if score>=.85:near.append(dict(left=row['id'],right=other['id'],dice=score))
    if near:raise ValueError('Near-duplicate cross-family review required: '+json.dumps(near))
    balance={arm:{field:dict(Counter(r[field] for r in rows if r['arm']==arm)) for field in ['label','language','domain']} for arm in ['general','targeted']}
    if balance['general']!=balance['targeted']:raise ValueError('Unmatched arms')
    out.mkdir(parents=True)
    (out/'candidates.jsonl').write_bytes(raw)
    (out/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
    for name,values in [('reviewed',rows),('general',[r for r in rows if r['arm']=='general']),('targeted',[r for r in rows if r['arm']=='targeted'])]:
        (out/f'{name}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in values),encoding='utf-8')
    summary=dict(rows=60,accepted_training_rows=60,human_approved=0,reviewer_type='ai',balance=balance,
        cumulative_new_accepted_training_rows=132,exact_duplicate_bodies=0,cross_family_dice085_flags=0,
        specification_sha256=hashlib.sha256(planpath.read_bytes()).hexdigest(),
        candidate_sha256=hashlib.sha256(raw).hexdigest(),reviewed_sha256=hashlib.sha256((out/'reviewed.jsonl').read_bytes()).hexdigest(),
        decisions_sha256=hashlib.sha256((out/'decisions.json').read_bytes()).hexdigest(),
        limitations=['Assistant-authored and non-blind assistant self-review, not independent human gold.',
                    'No API generation log or reproducible model revision/seed is claimed.',
                    'Automated near-duplicate checks do not establish semantic independence.',
                    'Targeted triples mainly contrast required action, resolution and missing timing; not a comprehensive temporal benchmark.',
                    'General grouping IDs are allocation buckets, not proof of shared semantic families.',
                    'No real-message text was loaded by this generator; all real evaluation stays separate.'])
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'results/assistant_expansion_batch2_review.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
