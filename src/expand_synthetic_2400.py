"""Deterministic fictional expansion. No real messages or evaluation data are read.

The assistant reviewed this scenario bank and rendering rules. Individual generated
rows receive structural/policy QA, NOT a claim of independent semantic review.
"""
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from action_policy import decide
from plan_final_generation import specs as make_specs

ROOT=Path(__file__).resolve().parents[1]
LEGACY=['final_assistant_reviewed_v1','briefed_reviewed_v1','assistant_expansion_batch2_v1',
        'assistant_deadline_batch3_v1','assistant_boundary_batch4_v1']
NEW='controlled_expansion_20270101'
# subject EN | action EN | subject HE | action HE; fictional, independently authored.
BANK={
'payments': '''
Water meter adjustment|settle the remaining water-meter adjustment charge|הפרש בחשבון המים|להסדיר את הפרש התשלום עבור בדיקת מד המים
Community garden fee|pay the community garden maintenance fee|דמי תחזוקת הגינה|לשלם את דמי התחזוקה של הגינה הקהילתית
Equipment deposit|transfer the agreed equipment rental deposit|פיקדון ציוד|להעביר את הפיקדון שסוכם עבור השכרת הציוד
Parking permit balance|settle the outstanding parking permit balance|יתרת תו חניה|להסדיר את יתרת התשלום עבור תו החניה
Membership installment|pay the outstanding sports club installment|תשלום למועדון הספורט|לשלם את התשלום שנותר למועדון הספורט
Electricity account correction|confirm the corrected electricity account charge|תיקון בחשבון החשמל|לאשר את החיוב המתוקן בחשבון החשמל
Registration payment|complete the registration payment for the ceramics course|תשלום הרשמה|להשלים את תשלום ההרשמה לקורס הקרמיקה
Bike locker invoice|pay the invoice for your bicycle locker|חשבונית תא אופניים|לשלם את החשבונית עבור תא האחסון לאופניים
Cleaning service balance|settle the balance for the booked cleaning service|יתרה לשירות ניקיון|להסדיר את יתרת התשלום עבור שירות הניקיון שהוזמן
Insurance payment method|replace the rejected payment method for the insurance installment|אמצעי תשלום לביטוח|להחליף את אמצעי התשלום שנדחה עבור תשלום הביטוח
''',
'appointments': '''
Hearing test booking|confirm attendance at the booked hearing test|בדיקת שמיעה|לאשר הגעה לבדיקת השמיעה שנקבעה
Dental consultation|send the requested form for the dental consultation|ייעוץ במרפאת שיניים|לשלוח את הטופס שהתבקש לקראת הייעוץ במרפאת השיניים
Vehicle inspection|confirm the vehicle inspection booking|בדיקת רכב|לאשר את ההזמנה לבדיקת הרכב
Pet vaccination visit|confirm attendance at the pet vaccination visit|חיסון לחיית מחמד|לאשר הגעה לתור לחיסון חיית המחמד
Optician fitting|choose a time for the required lens fitting|התאמת עדשות|לבחור שעה להתאמת העדשות הנדרשת
Physiotherapy intake|complete the intake form for the physiotherapy visit|קליטה לפיזיותרפיה|למלא את טופס הקליטה לביקור הפיזיותרפיה
Boiler inspection visit|confirm access for the scheduled boiler inspection|ביקורת דוד|לאשר גישה לביקורת הדוד שנקבעה
Passport appointment|confirm the reserved passport appointment|תור לדרכון|לאשר את התור ששוריין להנפקת הדרכון
Home measurement visit|send access instructions for the home measurement visit|מדידות בבית|לשלוח הנחיות כניסה לקראת ביקור המדידות בבית
Career consultation|complete the preparation form for the career consultation|ייעוץ תעסוקתי|למלא את טופס ההכנה לפגישת הייעוץ התעסוקתי
''',
'deliveries_services': '''
Repaired lamp collection|collect your repaired desk lamp|איסוף מנורה|לאסוף את מנורת השולחן שתוקנה
Wardrobe delivery|confirm the unloading access for your wardrobe delivery|משלוח ארון|לאשר את הגישה לפריקה עבור משלוח הארון
Router replacement|return the borrowed replacement router|החזרת נתב|להחזיר את הנתב החלופי שהושאל
Shoe repair approval|approve the quoted sole replacement for your shoes|אישור תיקון נעליים|לאשר את הצעת החלפת הסוליות לנעליים
Book order correction|confirm the corrected edition for your book order|תיקון הזמנת ספר|לאשר את המהדורה המתוקנת בהזמנת הספר
Refrigerator service|provide the serial number requested by the refrigerator service desk|שירות למקרר|למסור את המספר הסידורי שביקש מוקד השירות למקרר
Instrument rental return|return the rented keyboard to the equipment desk|החזרת קלידים|להחזיר את הקלידים השכורים לדלפק הציוד
Curtain delivery slot|choose the delivery slot for your curtains|משלוח וילונות|לבחור מועד משלוח עבור הווילונות
Replacement part order|approve the replacement part for your washing machine|חלק חלופי למכונת כביסה|לאשר את הזמנת החלק החלופי למכונת הכביסה
Parcel routing correction|confirm the corrected collection branch for your parcel|תיקון נקודת איסוף|לאשר את סניף האיסוף המתוקן עבור החבילה
''',
'administration': '''
Grant application document|upload the missing document for your research grant application|מסמך לבקשת מענק|להעלות את המסמך החסר לבקשת מענק המחקר
Library access renewal|submit the required proof for library access renewal|חידוש גישה לספרייה|להגיש את האישור הנדרש לחידוש הגישה לספרייה
Municipal permit form|sign the municipal event permit form|טופס היתר עירוני|לחתום על טופס ההיתר העירוני לאירוע
Tax declaration correction|submit the requested correction to your tax declaration|תיקון הצהרה|להגיש את התיקון שהתבקש בהצהרת המס
Scholarship confirmation|confirm the details on your scholarship application|פרטי בקשת מלגה|לאשר את הפרטים בבקשת המלגה
School enrollment consent|sign the consent form for school enrollment|אישור הרשמה לבית ספר|לחתום על טופס ההסכמה להרשמה לבית הספר
Travel document check|upload the missing travel document for the application|מסמך נסיעה חסר|להעלות את מסמך הנסיעה החסר לבקשה
Resident permit renewal|provide the requested residency proof for permit renewal|חידוש היתר תושב|למסור את אישור המגורים שהתבקש לחידוש ההיתר
Archive access application|complete the declaration for archive access|בקשת גישה לארכיון|למלא את ההצהרה הנדרשת לגישה לארכיון
Volunteer registration|submit the consent form for volunteer registration|הרשמה להתנדבות|להגיש את טופס ההסכמה להרשמה להתנדבות
''',
'personal_work': '''
Shift handover notes|send the required handover notes for your shift|סיכום העברת משמרת|לשלוח את סיכום העברת המשמרת שהתבקש
Team travel booking|confirm the passenger details for the team trip|פרטי נסיעה צוותית|לאשר את פרטי הנוסעים לנסיעה הצוותית
Office access card|collect the replacement office access card|כרטיס כניסה למשרד|לאסוף את כרטיס הכניסה החלופי למשרד
Project cost estimate|approve the cost estimate for your assigned project|הערכת עלויות לפרויקט|לאשר את הערכת העלויות לפרויקט שבאחריותך
Training attendance form|submit the attendance form for the workplace training|טופס נוכחות בהכשרה|להגיש את טופס הנוכחות בהכשרה במקום העבודה
Shared studio booking|confirm your part of the shared studio booking|הזמנה משותפת לסטודיו|לאשר את החלק שלך בהזמנה המשותפת לסטודיו
Equipment handover|sign the handover record for the work tablet|מסירת טאבלט עבודה|לחתום על רישום מסירת הטאבלט לעבודה
Neighborhood meeting|send the requested agenda item for the neighborhood meeting|נושא לישיבת שכונה|לשלוח את הנושא שהתבקש לסדר היום של ישיבת השכונה
Rehearsal room allocation|confirm the room allocation for your rehearsal group|הקצאת חדר חזרות|לאשר את הקצאת החדר לקבוצת החזרות
Expense reimbursement|upload the missing receipt for the work expense claim|החזר הוצאות עבודה|להעלות את הקבלה החסרה לבקשת החזר הוצאות העבודה
'''}
BANK={d:[line.split('|') for line in text.strip().splitlines()] for d,text in BANK.items()}
LABELS=['urgent','non_urgent','unclear']

def render(spec):
    i=int(spec['scenario_group'].rsplit('_',1)[1]); label=spec['requested_label']
    c=LABELS.index(label); language=spec['language']; he=language=='he'
    # Targeted triplets share the task; general triplets use independent tasks.
    bank_index=((i//10)+(c*3 if spec['arm']=='general' else 0))%10
    title,action,title_he,action_he=BANK[spec['domain']][bank_index]
    if he:title,action=title_he,action_he
    style=(i//100+(0 if spec['arm']=='targeted' else 2))%4
    mode=(i//10)%4
    receipt=datetime.fromisoformat('2027-01-01T10:00:00+02:00')+timedelta(days=i,hours=(i%3))
    stamp=receipt.isoformat(); day=receipt.strftime('%Y-%m-%d')
    facts=dict(action_status='required',received_at=stamp,deadline_at=None,explicit_immediate=False,contradictory=False)
    required_he=[f'נדרש ממך {action}.',f'כדי להשלים את הטיפול, יש {action}.',f'הבקשה הבאה עדיין ממתינה לביצוע שלך: {action}.',f'בטיפול זה חובה {action}.']
    required_en=[f'You are required to {action}.',f'To complete this case, you must {action}.',f'This task is still awaiting your completion: {action}.',f'For this case, it is mandatory to {action}.']
    main=(required_he if he else required_en)[style]
    hours=None; cutoff=None
    if label=='urgent':
        hours=[1,6,12,24,36,47,48,0.5][(i//2)%8]
        cutoff=receipt+timedelta(hours=hours);facts['deadline_at']=cutoff.isoformat()
        if mode==1:
            facts['explicit_immediate']=True
            timing='יש לבצע את הפעולה מיד עם קבלת הודעה זו.' if he else 'Complete this action immediately upon receiving this message.'
        elif mode==2:
            timing=f'המועד האחרון לביצוע הוא בעוד {hours:g} שעות מקבלת ההודעה.' if he else f'The deadline is {hours:g} hours after receipt of this message.'
        else:
            timing=(f'המועד האחרון לביצוע: {cutoff.isoformat()}.' if he else f'Action deadline: {cutoff.isoformat()}.')
    elif label=='non_urgent':
        if mode==0:
            hours=[49,50,60,72,96,120,168,240][(i//2)%8]
            cutoff=receipt+timedelta(hours=hours);facts['deadline_at']=cutoff.isoformat()
            timing=f'המועד האחרון לביצוע: {cutoff.isoformat()}.' if he else f'Action deadline: {cutoff.isoformat()}.'
        elif mode==1:
            facts['action_status']='optional'
            main=f'לפי בחירתך בלבד, אפשר {action}. אין חובה לעשות זאת.' if he else f'If you wish, you may {action}. This is entirely optional.'
            timing='האפשרות זמינה רק בשעתיים הקרובות; אין קנס או פגיעה בשירות אם מוותרים.' if he else 'This option is available for only two more hours; declining it carries no penalty or service loss.'
        elif mode==2:
            facts['action_status']='resolved'
            main=f'הבקשה הקודמת הייתה {action}. כעת הביצוע אושר והטיפול נסגר.' if he else f'The previous request was to {action}. Completion has now been confirmed and the case is closed.'
            timing='אין צורך בפעולה נוספת. אין לבצע שוב את הבקשה הישנה.' if he else 'No further action is needed. Do not repeat the old request.'
        else:
            facts['action_status']='none'
            main=f'המערכת תטפל אוטומטית בבקשה {action}. אין צורך בפעולה מצדך.' if he else f'The system will automatically handle the request to {action}. No action is needed from you.'
            timing='זהו עדכון לידיעה בלבד, גם אם כותרת ההודעה הקודמת ציינה דחיפות.' if he else 'This is an informational update, even if the previous subject line mentioned urgency.'
    else:
        if mode==0:
            timing='לא צוין מועד אחרון לביצוע.' if he else 'No completion deadline has been supplied.'
        elif mode==1:
            facts['action_status']='unknown'
            main=f'אם הבקשה עדיין פתוחה אצלך, יש {action} מיד. אם כבר נסגרה, אין צורך בפעולה.' if he else f'If this request is still open on your side, {action} immediately. If it has already closed, no action is needed.'
            timing='מצב הבקשה אצלך אינו מופיע בהודעה.' if he else 'Your current request status is not shown in this message.'
        elif mode==2:
            cutoff=receipt+timedelta(hours=24);facts['deadline_at']=cutoff.isoformat();facts['received_at']=None;stamp=''
            timing=f'המועד האחרון לביצוע: {cutoff.isoformat()}. זמן קבלת הודעה זו לא נשמר.' if he else f'Action deadline: {cutoff.isoformat()}. The receipt time for this message was not retained.'
        else:
            facts['contradictory']=True
            near=(receipt+timedelta(hours=12)).isoformat();far=(receipt+timedelta(hours=120)).isoformat()
            timing=f'המועד הרשום בכותרת הבקשה הוא {near}, אך בגוף הבקשה רשום {far}. לא צוין איזה מהם תקף.' if he else f'The request header gives {near}, but its body gives {far}. Neither is identified as the valid deadline.'
    # Independent case date is deliberately distinct from receipt/deadline and never a label rule.
    context=f'תאריך פתיחת הטיפול: {day}.' if he else f'Case opened on {day}.'
    pieces=[context,main,timing] if style%2==0 else [main,timing,context]
    text=' '.join(pieces)
    assert decide(facts)==label
    return dict(**{k:v for k,v in spec.items() if k not in ['received_at','status','generation_status','annotation_status','template_group']},
        template_group=f'controlled_bank_{spec["domain"]}_{bank_index:02}',
        received_at=stamp,subject=title,text=text,evidence=main+' '+timing,label=label,
        source_type='synthetic',status='reviewed_synthetic',generation_status='generated',
        annotation_status='ai_reviewed',generator='ChatGPT-authored deterministic scenario bank',
        generator_revision='controlled_expansion_20270101',generator_seed=None,
        generation_method='controlled_bilingual_template_instantiation',
        reviewer='ChatGPT assistant (bank and rule review)',reviewer_type='ai',human_approved=False,
        independent_human_gold=False,training_eligible=True,split='train',
        qa_status='reviewed_bank_and_rules_plus_exhaustive_structural_policy_checks',
        review_coverage='50 bilingual scenario definitions and all rendering branches; generated rows programmatically checked',
        individually_semantically_reviewed=False,reviewed_at='2027-01-01',
        authored_facts=facts,authored_hours_remaining=hours,scenario_bank_index=bank_index,
        render_style=style,policy_mode=mode,real_message_seed_used=False)

def main():
    old=[];sources=[]
    for name in LEGACY:
        p=ROOT/f'data/synthetic/{name}/reviewed.jsonl';raw=p.read_bytes()
        old.extend(json.loads(s) for s in raw.decode('utf-8').splitlines())
        sources.append(dict(batch=name,sha256=hashlib.sha256(raw).hexdigest()))
    assert len(old)==312
    specs_path=ROOT/'data/generated/final_v1/generation_specs.jsonl'
    # The original frozen plan used Windows CRLF. Preserve its exact bytes on Linux too.
    if not specs_path.exists():
        planned=(''.join(json.dumps(r)+'\r\n' for r in make_specs())).encode('utf-8')
        specs_path.parent.mkdir(parents=True,exist_ok=True)
        specs_path.write_bytes(planned)
    assert hashlib.sha256(specs_path.read_bytes()).hexdigest()=='a7721960016d44acb954d26b59e35b956d6846b23a2af835fcaed126f3dab93f','Generation plan changed'
    specs=[json.loads(s) for s in specs_path.read_text(encoding='utf-8').splitlines()]
    used={r['id'] for r in old}
    fresh=[render(s) for s in specs if s['id'] not in used]
    all_rows=old+fresh
    assert len(fresh)==2088 and len(all_rows)==2400
    assert len({r['id'] for r in all_rows})==2400
    normalized=[' '.join(r['text'].casefold().split()) for r in all_rows]
    assert len(set(normalized))==2400,'Duplicate text; do not inflate with IDs'
    assert all(('???' not in r['text']) and (r['language']!='he' or re.search('[\u0590-\u05ff]',r['text'])) for r in all_rows)
    for r in fresh:
        assert r['evidence'] in r['text']
        assert decide(r['authored_facts'])==r['label']
        assert r['authored_facts']['received_at']==(r['received_at'] or None)
    balance={arm:{key:dict(Counter(r[key] for r in all_rows if r['arm']==arm)) for key in ['label','language','domain']} for arm in ['general','targeted']}
    assert balance['general']==balance['targeted']
    assert all(v==400 for v in balance['general']['label'].values())
    assert all(v==600 for v in balance['general']['language'].values())
    assert all(v==240 for v in balance['general']['domain'].values())
    out=ROOT/f'data/synthetic/{NEW}';out.mkdir(exist_ok=True)
    def write(path,rows):
        raw=(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows)).encode('utf-8')
        path.write_bytes(raw);return hashlib.sha256(raw).hexdigest()
    new_hash=write(out/'reviewed.jsonl',fresh)
    bundle=ROOT/'data/synthetic/matched2400_v1';bundle.mkdir(exist_ok=True)
    hashes={arm:write(bundle/f'{arm}.jsonl',[r for r in all_rows if r['arm']==arm]) for arm in ['general','targeted']}
    report=dict(rows=2400,new_rows=2088,previous_rows=312,rows_per_arm=1200,balance=balance,
        new_batch=NEW,new_batch_sha256=new_hash,sources=sources,arm_sha256=hashes,
        specs_sha256=hashlib.sha256(specs_path.read_bytes()).hexdigest(),
        generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        exact_duplicate_bodies=0,new_bilingual_scenario_definitions=50,
        reviewed_at='2027-01-01',human_approved=0,final_test_used=False,real_message_seed_used=False,
        new_rows_individually_semantically_reviewed=0,
        limitations=['2088 rows are controlled template instantiations, not 2088 independent situations.',
          'AI reviewed the bilingual scenario bank and rendering branches; exhaustive automated QA is not independent semantic review.',
          'Template families overlap between experimental arms intentionally; all rows are training-only.',
          'Repeated phrasing and explicit timing cues may inflate synthetic evaluation; real evaluation is essential.',
          'Prior312 generation methods differ; retain method strata and frozen earlier experiments.'])
    for p in [out/'manifest.json',bundle/'manifest.json',ROOT/'results/synthetic2400_manifest.json']:
        p.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
