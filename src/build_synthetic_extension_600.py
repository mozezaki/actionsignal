"""600 fictional bilingual candidates from 50 authored scenarios and six conditions.

Reads no real messages. This extension does not modify the frozen 2400-row experiment.
Scenario/renderer review is not independent row-by-row human validation.
"""
import csv,hashlib,json,re
from collections import Counter
from datetime import datetime,timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BANK={
'payments': '''
Refund destination|confirm which refund method you want|אופן קבלת ההחזר|לאשר באיזו דרך לקבל את ההחזר
Duplicate debit dispute|submit the requested duplicate-debit statement|בירור חיוב כפול|לשלוח את ההצהרה שהתבקשה לגבי החיוב הכפול
Tuition payment arrangement|sign the agreed tuition payment schedule|הסדר תשלום שכר לימוד|לחתום על פריסת התשלומים שסוכמה לשכר הלימוד
Direct debit authorization|renew the authorization for your household direct debit|חידוש הרשאה לחיוב|לחדש את ההרשאה לחיוב חשבון הבית
Escrow release|approve release of the deposit after the completed rental|שחרור פיקדון|לאשר את שחרור הפיקדון לאחר סיום ההשכרה
Prepaid card balance transfer|choose where to transfer the remaining prepaid balance|העברת יתרה|לבחור לאן להעביר את היתרה בכרטיס הנטען
Installment correction|acknowledge the corrected installment amount|תיקון סכום תשלום|לאשר את סכום התשלום המתוקן
Rent receipt discrepancy|send the receipt needed to reconcile the rent payment|בירור תשלום שכירות|לשלוח את הקבלה הנדרשת להתאמת תשלום השכירות
Transit subscription debit|update the payment method for the transit subscription|תשלום מנוי נסיעות|לעדכן את אמצעי התשלום למנוי הנסיעות
Municipal credit allocation|select the bill to which your municipal credit should apply|שיוך זיכוי עירוני|לבחור לאיזה חשבון לשייך את הזיכוי העירוני
''',
'appointments': '''
Remote consultation connection|complete the connection check for your remote consultation|בדיקת חיבור לייעוץ מרחוק|להשלים את בדיקת החיבור לייעוץ מרחוק
Laboratory referral upload|upload the referral requested for your laboratory appointment|הפניה לתור במעבדה|להעלות את ההפניה שהתבקשה לתור במעבדה
Interpreter request|confirm the interpreter language for your booked visit|שפת התרגום בביקור|לאשר את שפת התרגום לביקור שנקבע
Accessibility arrangement|confirm the accessibility arrangement for your visit|סידור נגישות לביקור|לאשר את סידור הנגישות לביקור
Vaccination record check|send the requested vaccination record before the booked consultation|מסמך לקראת ייעוץ|לשלוח את פנקס החיסונים שהתבקש לקראת הייעוץ שנקבע
Clinic contact correction|correct the callback number on your appointment request|עדכון פרטי קשר למרפאה|לתקן את מספר הטלפון לחזרה בבקשת התור
Appointment transfer consent|approve transferring your appointment to the alternative branch|העברת תור לסניף אחר|לאשר את העברת התור לסניף החלופי
Waiting list place|accept or decline the place offered from the waiting list|מקום מרשימת המתנה|לאשר או לדחות את המקום שהוצע מרשימת ההמתנה
Sleep clinic questionnaire|complete the questionnaire requested for the scheduled visit|שאלון לקראת ביקור|למלא את השאלון שהתבקש לקראת הביקור שנקבע
Referral expiry check|contact the appointment desk about the expiring referral|בדיקת תוקף הפניה|לפנות למוקד התורים לגבי ההפניה שתוקפה עומד לפוג
''',
'deliveries_services': '''
Cold storage collection|arrange collection of your temperature-controlled order|איסוף הזמנה בקירור|לתאם איסוף של ההזמנה שנשמרת בקירור
Incorrect pickup code|request a replacement collection code from the service desk|תיקון קוד איסוף|לבקש ממוקד השירות קוד איסוף חלופי
Damaged order record|submit the requested photographs for your damaged-order case|תיעוד הזמנה שנפגעה|לשלוח את התמונות שהתבקשו לבירור ההזמנה שנפגעה
Return label confirmation|confirm that the return label matches your order|אישור תווית החזרה|לאשר שתווית ההחזרה תואמת להזמנה
Locker size change|choose a larger collection locker for your order|שינוי תא איסוף|לבחור תא איסוף גדול יותר להזמנה
Technician parking access|arrange access for the service vehicle|כניסה לרכב שירות|להסדיר כניסה לרכב השירות
Water filter replacement|approve the replacement filter listed in your service request|אישור מסנן חלופי|לאשר את המסנן החלופי שמופיע בבקשת השירות
Stored furniture release|send the release authorization for your stored furniture|שחרור ריהוט מאחסון|לשלוח אישור לשחרור הריהוט מהאחסון
Misrouted delivery correction|select the correct destination branch for the misrouted order|תיקון ניתוב משלוח|לבחור את סניף היעד הנכון להזמנה שנותבה בטעות
Warranty inspection consent|approve the inspection needed for your warranty case|בדיקה במסגרת אחריות|לאשר את הבדיקה הנדרשת לטיפול במסגרת האחריות
''',
'administration': '''
Fine appeal document|submit the missing document for your fine appeal|מסמך לערעור על קנס|להגיש את המסמך החסר לערעור על הקנס
Debt arrangement response|confirm whether you accept the proposed repayment arrangement|תשובה להצעת הסדר חוב|לאשר אם הצעת הסדר התשלומים מקובלת
Tax refund identity check|complete the identity verification requested for your refund application|אימות בבקשת החזר מס|להשלים את אימות הזהות שהתבקש בבקשת החזר המס
Professional license declaration|submit the declaration required for your professional license renewal|הצהרה לחידוש רישיון|להגיש את ההצהרה הנדרשת לחידוש הרישיון המקצועי
Residence record correction|confirm the correction requested for your residence record|תיקון רישום מגורים|לאשר את התיקון שהתבקש ברישום המגורים
Course prerequisite proof|provide proof of the prerequisite for your course registration|אישור תנאי קבלה לקורס|להציג אישור עמידה בתנאי הקבלה לקורס
Exam accommodation document|upload the missing document for your examination accommodation request|מסמך לבקשת התאמות|להעלות את המסמך החסר לבקשת ההתאמות בבחינה
Public hearing response|submit your response to the hearing notice addressed to you|תגובה להודעת שימוע|להגיש תגובה להודעת השימוע שנשלחה אליך
Benefit renewal evidence|provide the evidence requested for renewal of your benefit|מסמך לחידוש זכאות|להמציא את האישור שהתבקש לחידוש הזכאות
Digital signature correction|replace the invalid signature on your submitted application|תיקון חתימה בבקשה|להחליף את החתימה שאינה תקינה בבקשה שהוגשה
''',
'personal_work': '''
Shared file access removal|download your own files before shared-folder access is removed|סיום גישה לתיקייה|להוריד את הקבצים שלך לפני סיום הגישה לתיקייה המשותפת
On-call availability|confirm your availability for the assigned on-call duty|אישור זמינות לכוננות|לאשר זמינות לכוננות ששובצת אליה
Payroll bank details check|verify the payroll account details using the employee portal|בדיקת פרטי חשבון לשכר|לבדוק את פרטי החשבון לשכר בפורטל העובדים
Work laptop return|arrange return of the loaned work laptop|החזרת מחשב מושאל|לתאם את החזרת המחשב הנייד שהושאל לעבודה
Visitor escort assignment|confirm the assigned escort arrangement for the visitor|ליווי אורח|לאשר את סידור הליווי שנקבע לאורח
Project handover acceptance|acknowledge receipt of the project handover materials|אישור קבלת חומרי חפיפה|לאשר את קבלת חומרי החפיפה לפרויקט
Shared utility authorization|sign the authorization needed to transfer the shared utility account|הרשאה לחשבון משותף|לחתום על ההרשאה הנדרשת להעברת חשבון השירות המשותף
Building key replacement|collect the replacement key after the building lock change|איסוף מפתח חלופי|לאסוף את המפתח החלופי לאחר החלפת מנעול הבניין
Emergency contact update|update the emergency contact field in your employee record|עדכון איש קשר|לעדכן את שדה איש הקשר לשעת חירום ברשומת העובד
Team equipment allocation|confirm the equipment allocation recorded for your team|אישור הקצאת ציוד|לאשר את הקצאת הציוד שנרשמה לצוות
'''}

def generate():
    rows=[]
    for domain,bank in BANK.items():
        for i,line in enumerate(bank.strip().splitlines()):
            title,action,title_he,action_he=line.split('|');family=f'extension600_{domain}_{i:02d}'
            receipt=datetime.fromisoformat('2027-02-03T09:00:00+02:00')+timedelta(days=i)
            near=(receipt+timedelta(hours=24)).strftime('%Y-%m-%d %H:%M %z')
            far=(receipt+timedelta(hours=96)).strftime('%Y-%m-%d %H:%M %z')
            for language in ['en','he']:
                if language=='en':
                    variants=[
                        ('immediate','urgent',f'Please {action} immediately. Your response is required to proceed with this case.'),
                        ('near_deadline','urgent',f'The next step is to {action}. This is required, and the deadline is {near}.'),
                        ('later_deadline','non_urgent',f'Please {action} by {far}. This is the final deadline for the requested step.'),
                        ('resolved','non_urgent',f'Update on the request to {action}: it has been completed and recorded. Nothing else is needed from you.'),
                        ('missing_receipt','unclear',f'We are waiting for you to {action}. Please complete this required step by {near}.'),
                        ('missing_deadline','unclear',f'Your case is waiting for you to {action}. Please reply once this has been done.')]
                else:
                    variants=[
                        ('immediate','urgent',f'נדרש {action} באופן מיידי. הטיפול במקרה ממתין לתגובה שלך.'),
                        ('near_deadline','urgent',f'השלב הבא הוא {action}. זהו שלב חובה ויש להשלים אותו עד {near}.'),
                        ('later_deadline','non_urgent',f'יש {action} עד {far}. זהו המועד האחרון להשלמת השלב המבוקש.'),
                        ('resolved','non_urgent',f'עדכון לגבי הבקשה {action}: הפעולה הושלמה ונרשמה במערכת. אין צורך בפעולה נוספת מצדך.'),
                        ('missing_receipt','unclear',f'אנו ממתינים לביצוע הפעולה: {action}. יש להשלים את שלב החובה הזה עד {near}.'),
                        ('missing_deadline','unclear',f'הטיפול ממתין לביצוע הפעולה: {action}. נא להשיב לאחר השלמתה.')]
                for condition,label,text in variants:
                    rows.append(dict(id=f'{family}_{language}_{condition}',source_type='synthetic',
                        generator='assistant_authored_scenarios_deterministic_renderer',domain=domain,language=language,
                        subject=title_he if language=='he' else title,text=text,label=label,
                        received_at=None if condition=='missing_receipt' else receipt.isoformat(),
                        scenario_family=family,condition=condition,split='unassigned_extension_candidate',
                        annotation_status='authored_policy_label_pending_independent_validation',human_approved=False,
                        independent_human_gold=False,training_eligible=False,final_test_eligible=False,
                        included_in_frozen_2400=False,real_message_input=False))
    return rows

def main():
    out=ROOT/'data/generated/synthetic_extension_600_v1'
    if out.exists():raise FileExistsError('Do not overwrite extension')
    rows=generate();texts=[' '.join(r['text'].lower().split()) for r in rows]
    assert len(rows)==600 and len(set(texts))==600
    assert len({r['scenario_family'] for r in rows})==50
    assert Counter(r['label'] for r in rows)==dict(urgent=200,non_urgent=200,unclear=200)
    assert all(bool(re.search(r'[\u0590-\u05ff]',r['text']))==(r['language']=='he') for r in rows)
    out.mkdir(parents=True)
    path=out/'candidates.jsonl';path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    with (out/'candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    report=dict(rows=600,labels=dict(Counter(r['label'] for r in rows)),languages=dict(Counter(r['language'] for r in rows)),
        domains=dict(Counter(r['domain'] for r in rows)),scenario_families=50,conditions_per_family_per_language=6,
        exact_duplicate_bodies=0,missing_receipt_condition_rows=100,real_messages_read_by_generator=0,
        generation_method='Assistant-authored bilingual task bank with deterministic six-condition rendering; no local model generation.',
        candidate_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        human_approved=0,training_rows_added=0,frozen_experiment_changed=False,
        limitations=['600 rendered examples are 50 scenario families, not 600 independent scenarios.',
            'Regular wording makes this a controlled extension, not evidence of realistic message diversity.',
            'Scenario bank and rendering rules received assistant review; individual rows are not independent human gold.',
            'Keep all conditions and both languages of a family together when splitting.',
            'Separate from frozen 2400-row experiments; no old score can be attributed to these new candidates.'])
    for p in [out/'summary.json',ROOT/'results/synthetic_extension_600.json']:p.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
