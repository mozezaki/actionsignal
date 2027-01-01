"""Build a public-safe English evidence draft and Hebrew notes from aggregate reports."""
import argparse
import hashlib
import html
import json
import statistics
import sys
import textwrap
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

BG='#102033';FG='#edf4fc';MUTED='#b5c6da';ACCENT='#68dcc0';CORAL='#ed9b80'
W,H=13.333,7.5

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
    out=args.out
    if out.exists():raise FileExistsError('Keep earlier presentation snapshots')
    out.mkdir(parents=True)
    files=['gliclass_reviewed_pilot_multiseed','reviewed_pilot_model_comparison','receipt_masking_development_ablation',
           'extraction_development_ablation','real_evaluation_readiness','public_real_review_progress','briefed_generation_pilot_review',
           'new_synthetic_inventory','matched156_model_comparison','fixed30_update_comparison','temporal_v1_156','temporal_extraction_v1']
    files += ['synthetic2400_manifest','synthetic2400_quality','real_email_ai_review_20270101']
    files += ['real_inventory_review_followup_001','real_inventory_review_followup_002',
              'real_scale_pool_selection','synthetic_extension_600']
    for optional in ['matched1200_model_comparison','temporal_v1_1200','temporal_prediction_examples',
                     'expanded_ai_agreement_results','qwen_expanded_agreement_results','real_inventory_review_followup_003',
                     'qwen_extraction_quote_audit','qwen_whitespace_parser_ablation']:
        if (ROOT/f'results/{optional}.json').exists():files.append(optional)
    reports={n:json.loads((ROOT/f'results/{n}.json').read_text(encoding='utf-8')) for n in files}
    g=reports[files[0]];t=reports[files[1]];receipt=reports[files[2]];q=reports[files[3]]
    assert g['development_rows']==36 and not g['final_test'] and not q['final_test']
    assert reports['briefed_generation_pilot_review']['cumulative_new_accepted_training_rows']==72
    plt.rcParams.update({'font.family':'Arial','font.size':14})
    def chart(name):
        fig,ax=plt.subplots(figsize=(11.6,4.35),layout='constrained');fig.patch.set_facecolor(BG);ax.set_facecolor(BG)
        ax.tick_params(colors=FG);ax.xaxis.label.set_color(FG);ax.yaxis.label.set_color(FG);ax.title.set_color(FG)
        for sp in ax.spines.values():sp.set_color(MUTED)
        return fig,ax,out/name
    fig,ax,p=chart('matched_models.png')
    for i,arm in enumerate(['general','targeted']):
        linear=t['summaries'][arm]['mean_macro_f1'];vals=[r['finetuned']['macro_f1'] for r in g['runs'] if r['arm']==arm]
        ax.bar(i-.18,linear,.33,color=MUTED,label='TF-IDF' if i==0 else None)
        ax.bar(i+.18,statistics.mean(vals),.33,color=ACCENT,yerr=statistics.stdev(vals),capsize=7,label='Fine-tuned GLiClass' if i==0 else None)
        ax.scatter([i+.18-.05,i+.18,i+.18+.05],vals,color=BG,edgecolors=FG,zorder=4,s=45)
        ax.text(i-.18,linear+.015,f'{linear:.3f}',color=FG,ha='center')
        ax.text(i+.18,max(vals)+.035,f'{statistics.mean(vals):.3f}',color=FG,ha='center')
    ax.set(xticks=[0,1],xticklabels=['General synthetic','Targeted synthetic'],ylabel='Macro-F1 (higher is better)',ylim=(0,.75))
    ax.legend(facecolor=BG,labelcolor=FG,loc='upper left');fig.savefig(p,dpi=170);plt.close(fig)
    fig,ax,p=chart('receipt_masking.png')
    for run,color in zip(receipt['runs'],[ACCENT,CORAL,'#9eb9ff']):
        values=[run['conditions'][c]['macro_f1'] for c in ['receipt_present','receipt_hidden']]
        ax.plot([0,1],values,'o-',color=color,linewidth=2,label=f"Seed {run['seed']}")
    ax.set(xticks=[0,1],xticklabels=['Receipt present','Receipt hidden'],ylabel='Macro-F1',ylim=(.40,.65),xlim=(-.2,1.2))
    ax.legend(facecolor=BG,labelcolor=FG);fig.savefig(p,dpi=170);plt.close(fig)
    qm=q['extraction_policy']['metrics']
    if 'qwen_expanded_agreement_results' in reports:
        qm=next(r for r in reports['qwen_expanded_agreement_results']['runs'] if r['variant']=='qwen3_extract')
        qm=dict(qm,macro_f1=qm['agreement_macro_f1'])
    fig,ax,p=chart('extraction_confusion.png')
    matrix=qm['confusion_matrix'][:3];maximum=max(max(row) for row in matrix)
    image=ax.imshow(matrix,cmap='Blues',vmin=0,vmax=maximum,aspect='auto')
    for i,row in enumerate(matrix):
        for j,value in enumerate(row):ax.text(j,i,str(value),ha='center',va='center',fontsize=23,color='white' if value>maximum/2 else BG)
    ax.set(xticks=range(4),xticklabels=['Urgent','Non-urgent','Unclear','Invalid'],yticks=range(3),
           yticklabels=[f'{label} ({sum(row)})' for label,row in zip(['Urgent','Non-urgent','Unclear'],matrix)],
           xlabel='Predicted label',ylabel='AI reference label' if 'qwen_expanded_agreement_results' in reports else 'Human development label')
    fig.savefig(p,dpi=170);plt.close(fig)
    slides=[]
    def add(title,kicker,body,notes,seconds=55,table=None,plot=None,caption=''):
        slides.append(dict(title=title,kicker=kicker,body=body,notes=notes,seconds=seconds,table=table,plot=plot,caption=caption))
    add('ActionSignal','BILINGUAL NOTIFICATION URGENCY',
        ['Can matched action/deadline contrasts improve triage for Hebrew/English users?',
         'Input: message, subject and genuine receipt time when available.',
         'Output: urgent / non-urgent / unclear.',
         'Evidence draft: experiments completed; independent final evaluation pending.'],
        'אני מציג את ActionSignal: סיווג הודעות לפי הצורך בפעולה והזמן שנותר. השאלה היא האם דוגמאות סינתטיות עם שינוי מבוקר בפעולה או במועד עוזרות יותר מדוגמאות כלליות. זו טיוטת ראיות מעודכנת, ולא טענה שהפרויקט הסתיים. עדיין אין ציון על מבחן סופי עצמאי.',35)
    add('Urgency is a decision policy','TASK DEFINITION',
        ['Urgent: required action within 48h, or explicit immediate/ASAP action.',
         'Non-urgent: optional, completed, no action, or a clearly later deadline.',
         'Unclear: required action or timing cannot be established.',
         'Same-day cancellations without an explicit action: policy decision still pending.'],
        'דחיפות אינה רק הופעה של המילה דחוף. אנחנו מפרידים בין חובה לבצע פעולה לבין אפשרות, ובין מועד קרוב לבין מועד חסר. חשוב לומר שהכלל לגבי ביטול תור באותו יום עדיין לא הוכרע. לא שיניתי בדיעבד את התוויות או התוצאות כדי להתאים לכלל חדש.',55)
    add('One situation, three labels','ACTUAL REVIEWED SYNTHETIC CONTRAST',[],
        'זו דוגמה סינתטית שבאמת קיימת בקובץ, ולא דוגמה מהודעות פרטיות. זמן הקבלה הוא שני בינואר בעשר. תשלום עד שלושה בינואר בצהריים משאיר עשרים ושש שעות ולכן דחוף. עד שמונה בינואר משאיר מאה ארבעים ושש שעות ולכן לא דחוף. כשהחובה נשארת אבל המועד חסר, התווית לא ברורה. אלה קטעים מקוצרים מההודעות, לא תוצאות חיזוי.',60,
        table=[['Receipt: 2 Jan 2027, 10:00 +02:00','Policy label'],
               ['Studio rental fee due 3 January at noon (26h).','Urgent'],
               ['Same fee due 8 January at noon (146h).','Non-urgent'],
               ['Same fee required; deadline not supplied.','Unclear']],
        caption='Shortened excerpts from briefed_reviewed_v1. Synthetic, AI-reviewed; no human approval.')
    add('Data counts are not interchangeable','PROVENANCE AND REVIEW STATUS',[],
        'כאן חשוב לא לחבר את כל המספרים למספר מרשים אחד. יש שבעים ושתיים הודעות סינתטיות חדשות שהעוזר בדק, אבל הניסויים האחרונים השתמשו רק בשישים הראשונות. שלושים ושש הודעות אמיתיות כבר שימשו לפיתוח. שלושים ושמונה החלטות אנושיות נוספות עדיין ממתינות לבדיקת קבוצות, והן כמעט כולן לא דחופות. מאה חמישים ושבע התוויות הציבוריות הן זמניות של AI. שישים מועמדים חדשים מחכים לבדיקה שלי.',70,
        table=[['Collection','Count','Permitted interpretation'],['New synthetic','72','AI-reviewed; 60 used in current training pilot'],
               ['Seen real development','36','6 urgent / 19 non-urgent / 11 unclear'],['Additional human review','38','36 non-urgent; 1 urgent; 1 unclear; pending audit'],
               ['Public real AI labels','157','Development only; provisional labels'],['Fresh public candidates','60','Awaiting human decisions; no model evaluation']],
        caption='Historical 210 synthetic rows and nine reserved private candidates remain separate; no final test score.')
    add('Real-source expansion has limits','NUS SMS + ENRON',
        ['988 candidates screened:488 SMS and500 emails; neither source supplies our urgency gold.',
         'Enron intake uses an incomplete archive prefix; sampling is keyword-enriched.',
         'Receipt time is unverified in these public sources; source dates are kept separate.',
         'Reviewed IDs, source groups and approximate families are tracked to reduce leakage.'],
        'חיפשנו מקורות אמיתיים לפני הגדלה של הסינתטי. מצאנו SMS ממאגר NUS ומיילים מ-Enron, אבל הם לא מאגר מוכן למשימה שלנו. הסינון מכוון למילות פעולה וזמן ולכן אינו מדגם שמייצג שכיחות טבעית. בנוסף, תאריך שליחה אינו בהכרח זמן קבלה. המקורות ישנים וייתכן שהופיעו באימון מוקדם של המודלים. לכן גם הפרדה מקומית אינה מבטיחה עצמאות מוחלטת.',55,
        caption='Sources: github.com/kite1988/nus-sms-corpus · cs.cmu.edu/~enron/')
    add('Generation needs semantic review','FAILED ATTEMPTS ARE PART OF THE EVIDENCE',
        ['Native Hebrew drafts had poor wording; valid JSON did not guarantee valid labels.',
         'Brief-guided trial:12 English drafts, then explicit review and 6 Hebrew adaptations.',
         '3 English drafts unchanged;3 repaired; all 6 Hebrew outputs reviewed as adaptations.',
         'Example removed: “more than48 hours after receipt” inside the notification text.'],
        'ניסיונות ההפקה המקומיים חשפו בעיה אמיתית: גם כשקובץ עובר בדיקת מבנה, ההודעה יכולה להיות לא טבעית או להסביר את כללי הסיווג במקום להישמע כמו הודעה. ניסינו תדריכים מפורשים ואז עיבוד לעברית. תיעדנו את הטיוטה, כל תיקון ומקור ההפקה. אי אפשר להציג את זה כביקורת אנושית עצמאית או לאשר אלפי הודעות אוטומטית.',55,
        caption='Generation method differs from the original 60; retain matched method strata in later comparisons.')
    add('Three model families, explicit roles','BASELINE · FINE-TUNING · INSTRUCTION MODEL',[],
        'ההשוואה כוללת בסיס פשוט, מסווג רב-לשוני שעבר אימון אמיתי, ומודל הוראות מודרני. הבסיס חשוב דווקא משום שהוא זול: אם הוא מספיק טוב, צריך להצדיק מודל כבד יותר. GLiClass עבר עדכון של כל המשקולות. ב-Qwen בדקנו אפס דוגמאות, שלוש דוגמאות, וגם חילוץ עובדות וכלל החלטה. החילוץ הוא וריאנט של אותו מודל, לא משפחת מודלים רביעית.',55,
        table=[['Model','Role','Configuration'],['Character TF-IDF + logistic','Cheap baseline','3–5grams; balanced; C=1'],
               ['GLiClass multilingual mini','Main trained classifier','Full-weight fine-tuning; pinned revision'],
               ['Qwen3-4B-Instruct-2507','Instruction comparator','Zero-shot /3-shot / extraction+policy']],
        caption='Same 36 development messages. Qwen prompt experiments are separate from the matched30/arm training study.')
    add('Matched pilot: what was controlled','30 SYNTHETIC MESSAGES PER ARM',
        ['Each arm:10/class,15 Hebrew +15 English,6/domain across five domains.',
         'GLiClass:5 epochs, learning rate1e-5, batch1, accumulation5;30 updates/run.',
         'Seeds42 /123 /2026; fixed last epoch, no best-seed selection.',
         'All six checkpoints reloaded successfully. Identical data hashes for the TF-IDF comparison.'],
        'כל זרוע קיבלה שלושים דוגמאות עם אותן התפלגויות של שפה, תחום ותווית. בחרנו מראש מספר אפוקים וסידס ולא בחרנו בדיעבד את הריצה הטובה ביותר. כל צ׳קפוינט נשמר ונטען מחדש. ההתאמה לא הופכת את הניסוי למבודד לחלוטין: התוכן שונה וגם מספר המצבים והקשרים משפיע. זה פיילוט קטן על סט פיתוח שכבר ראינו.',60,
        caption='Labels are AI self-reviewed. Input fields: received_at, subject, text; labels/evidence are not input text.')
    add('Targeted data helps one model, hurts another','MATCHED PILOT RESULTS',[],
        'ב-GLiClass הממוצע עולה מכמעט חצי ל-0.535, והזרוע הממוקדת טובה יותר בשלושת הסידס. לעומת זאת, ב-TF-IDF אותה אסטרטגיה יורדת מ-0.433 ל-0.368. לכן המסקנה אינה שדאטה ממוקד תמיד טוב יותר. יש כאן השפעה שתלויה במודל ובפיילוט. הקווים מציגים סטיית תקן בין סידס, לא רווח סמך על אוכלוסיית הודעות חדשה.',70,
        plot='matched_models.png',caption='Mean macro-F1; GLiClass bars ± sample SD across 3 seeds; dots show every seed. Same 36 seen real messages.')
    add('Qwen: prompting and explicit policy','SEPARATE DEVELOPMENT ABLATION',[],
        'באותן שלושים ושש הודעות, שלוש דוגמאות בפרומפט משפרות מאוד לעומת אפס דוגמאות. חילוץ עובדות ואז כלל החלטה נותן ציון מעט גבוה יותר, אבל גם שלוש תשובות לא תקינות וזמן ריצה גבוה יותר. לא נסיק שהמערכת עם הכלל ניצחה באופן מובהק: בניתוח אי-הוודאות ההפרש מול few-shot כולל גם אפס.',70,
        table=[['Qwen condition','Macro-F1','Mean seconds/message','Invalid'],
               ['Direct zero-shot',f"{q['direct_zero_shot']['macro_f1']:.3f}",f"{q['direct_zero_shot']['mean_seconds_per_message']:.2f}",'0'],
               ['Direct3-shot',f"{q['direct_three_shot']['macro_f1']:.3f}",f"{q['direct_three_shot']['mean_seconds_per_message']:.2f}",'0'],
               ['Extraction + policy',f"{qm['macro_f1']:.3f}",f"{qm['mean_seconds_per_message']:.2f}",str(qm['invalid_outputs'])]],
        caption='Local RTX5070Ti. Fixed greedy prompts; invalid outputs count as errors. Three shots are older synthetic examples.')
    add('Does receipt time affect predictions?','INPUT-MASKING ABLATION',[],
        'הסתרנו רק את זמן הקבלה, בלי לשנות תוויות ובלי לאמן שוב. לפני ההסתרה וידאנו שהצ׳קפוינטים משחזרים בדיוק את התחזיות הקודמות. הממוצע יורד מ-0.535 ל-0.507, אבל בסיד אחד יש שיפור קטן. המודל רגיש לשדה הזמן, אך זה עדיין לא מוכיח שהוא מחשב זמנים נכון. צריך סט נפרד שבו ההבדל בין הדוגמאות הוא הזמן בלבד.',55,
        plot='receipt_masking.png',caption='Targeted checkpoints; gold unchanged.6–11 predictions change per seed. This is not a dedicated temporal benchmark.')
    add('Urgent misses remain a central weakness','EXTRACTION + POLICY: ERROR COUNTS',[],
        'המטריצה מראה למה לא מספיק להציג רק את הציון הכולל. מתוך שש הודעות דחופות המערכת מזהה שלוש. שתיים מקבלות תווית אחרת ואחת נכשלת בפורמט או באימות. מתוך אחת-עשרה הודעות לא ברורות, ארבע מסווגות כלא דחופות ושתיים לא תקינות. אלה מגבלות משמעותיות במערכת שאמורה לעזור עם הודעות חשובות.',60,
        plot='extraction_confusion.png',caption='Counts on 36 historical development messages. Invalid includes extraction/evidence validation failures.')
    interval=q['paired_family_bootstrap']['extraction_policy_zero_shot_minus_direct_three_shot']['percentile_95_interval']
    add('Uncertainty limits the claim','VARIATION IS NOT TEST INDEPENDENCE',
        ['Targeted GLiClass: mean macro-F1 0.535; sample seed SD 0.046.',
         f'Extraction minus3-shot: +0.032; family-bootstrap interval [{interval[0]:.3f}, {interval[1]:.3f}].',
         '5,000 paired resamples of 35 provisional families; interval includes zero.',
         'Repeated development-set reuse and small class counts remain unresolved.'],
        'יש שני סוגי אי-ודאות שונים. שונות בין סידס מתארת את תהליך האימון על אותו דאטה. bootstrap של משפחות מתאר רגישות למדגם שנצפה, בהנחה שהקיבוץ נכון. אף אחד מהם לא הופך סט פיתוח שנעשה בו שימוש חוזר למבחן עצמאי. ההפרש הקטן בין חילוץ לבין שלוש דוגמאות אינו בסיס לטענה מובהקת.',55)
    add('What is complete—and what is not','SUBMISSION GATES',[],
        'הטבלה הזאת צריכה להיות מעודכנת לפני ההגשה. כבר קיימים אימון אמיתי, השוואת מודלים, אבלציות ותיעוד של כישלונות. עדיין אין את כמות הדאטה המתוכננת ואין מבחן סופי נעול. שלושים ושמונה ההחלטות האנושיות הקיימות מכילות רק דוגמה דחופה אחת ודוגמה לא ברורה אחת. שישים המועמדים החדשים נועדו לחזק את הבדיקה, אבל עצם הכנתם אינה אישור לתוויות.',60,
        table=[['Completed evidence','Still required before final claims'],['72 reviewed new synthetic rows','Target 2,400; 2,328 remaining'],
               ['Three model families; actual fine-tuning','Larger matched training runs'],['Controlled pilot and masking ablation','Dedicated temporal contrast benchmark'],
               ['Human-review workflow +60 fresh candidates','Human labels, final group audit, locked test']],
        caption='Additional human review: 36 non-urgent, 1 urgent, 1 unclear. Too few rare-class examples for reliable performance claims.')
    add('Current conclusion','MODEST, TESTABLE CONTRIBUTION',
        ['Built: bilingual data/review pipeline with explicit provenance and approval boundaries.',
         'Observed: targeted augmentation has model-dependent effects in the small pilot.',
         'Observed: explicit extraction/policy reduces some errors, but introduces invalid outputs and latency.',
         'Not established: reliable improvement on unseen real notifications.'],
        'התרומה כרגע היא תהליך דו-לשוני שניתן לבדוק ולשחזר, יחד עם ניסויים שמראים גם תוצאות שליליות. החידוש המוצע הוא הפרדה מבוקרת בין צורך בפעולה, זמן ואי-ודאות, ולא עצם השימוש במודל חדש. עדיין לא הוכחנו שיפור על הודעות אמיתיות שלא ראינו. זו בדיוק הטענה שהניסוי הסופי צריך לבדוק.',50)
    add('Reproduce and finish','REPOSITORY + NEXT ACTIONS',
        ['Repository: github.com/mozezaki/actionsignal',
         'Evidence: results/*; commands and caveats: docs/*; checkpoint predictions stay private.',
         'Next: human real-message review → group/policy freeze → balanced expansion → final evaluation.',
         'Complete by 9 January 2027. This draft must be updated after the remaining experiments.'],
        'לסיום, הקוד והתוצאות המסכמות נמצאים בגיטהאב. הודעות פרטיות ותחזיות ברמת הודעה לא מפורסמות. לפני ההגשה נדרש להשלים תוויות אמיתיות, להקפיא את הכללים והקבוצות, להרחיב את האימון ולבצע את ההערכה הסופית. אם שואלים האם הכול מוכן, התשובה כרגע היא לא: הפיילוטים מוכנים, אבל הניסוי המאשר עדיין חסר.',35,
        caption='Guide: apartsin.com/teaching/guides/final-presentation.html · Related work: empushy.github.io/momm22/')
    # Refresh current evidence while retaining the original 16-slide / 15-minute structure.
    inventory=reports['new_synthetic_inventory'];expanded=reports['matched156_model_comparison'];fixed=reports['fixed30_update_comparison']
    assert inventory['new_accepted_training_rows']==2400 and len(fixed['runs'])==6
    slides[3]['table'][1]=['New synthetic','312','AI self-reviewed;156/arm; no human gold']
    slides[3]['notes']='יש לנו כעת 312 הודעות סינתטיות חדשות, 156 בכל זרוע. כולן נבדקו בידי עוזר AI ולא בידי מעריך אנושי עצמאי. סט הפיתוח מכיל רק 36 הודעות אמיתיות שכבר שימשו לניסויים. ההחלטות האנושיות הנוספות והמועמדים לבדיקה אינם מבחן סופי נעול.'
    slides[7].update(title='Matched expansion: fixed settings',kicker='156 SYNTHETIC MESSAGES PER ARM',
        body=['Each arm:52/class;78 Hebrew +78 English; matched domain counts.',
              'Full-weight GLiClass:5 epochs, learning rate1e-5;160 updates/run.',
              'Seeds42 /123 /2026; all six saved checkpoints verified.',
              'Same36 seen real messages; more updates and content both changed.'],
        notes='הרחבנו ל-156 דוגמאות בכל זרוע ושמרנו על איזון שפות ותוויות. שמרנו גם על הגדרות האימון, אבל חמישה אפוקים על יותר דאטה יוצרים יותר עדכוני משקולות: 160 במקום 30. לכן אי אפשר לייחס את ההבדל רק לכמות הדאטה. כל ששת הצ׳קפוינטים נטענו מחדש ונבדקו.')
    slides[8].update(title='More synthetic data did not help',kicker='MEAN MACRO-F1: THREE SEEDS',plot=None,
        table=[['Condition','General','Targeted'],
               ['GLiClass:30 rows /30 updates',f"{g['summaries']['general']['mean_macro_f1']:.3f}",f"{g['summaries']['targeted']['mean_macro_f1']:.3f}"],
               ['GLiClass:156 rows /160 updates',f"{expanded['summaries']['gliclass']['general']['mean_macro_f1']:.3f}",f"{expanded['summaries']['gliclass']['targeted']['mean_macro_f1']:.3f}"],
               ['Expanded pool /30-update cap',f"{fixed['summaries']['general']['mean_macro_f1']:.3f}",f"{fixed['summaries']['targeted']['mean_macro_f1']:.3f}"],
               ['TF-IDF:156 rows',f"{expanded['summaries']['tfidf']['general']['mean_macro_f1']:.3f}",f"{expanded['summaries']['tfidf']['targeted']['mean_macro_f1']:.3f}"]],
        notes='זו התוצאה השלילית המרכזית: הגדלת הדאטה לא שיפרה את הממוצע. גם הגבלת האימון לשלושים עדכונים לא החזירה את תוצאת הפיילוט. בהגבלה הזאת המודל רואה 150 מתוך 156 דוגמאות פעם אחת, לעומת חזרה על שלושים דוגמאות בפיילוט. לא בחרנו את הסיד הטוב ביותר. זה לא מוכיח שדאטה סינתטי תמיד מזיק, אלא שההרחבה המסוימת הזאת לא סיפקה שיפור.',
        caption='Same36 seen real rows. Cap sees150/156 rows once. Expanded GLiClass seed SD:0.083 general /0.040 targeted.')
    slides[8]['widths']=[7.4,2.3,2.3]
    slides[10].update(title='Sensitivity is not correct time reasoning',kicker='SYNTHETIC TEMPORAL DIAGNOSTIC',plot=None,
        table=[['Check','Expanded GLiClass','Qwen extraction + policy'],
               ['49h to48h label transition','0/4 in every seed','4/4'],
               ['Missing receipt handled','0/4 in every seed','4/4'],
               ['Optional urgency decoys','2-4/4 across runs','3/4'],
               ['All six variants correct','0/4 families','3/4 families']],
        notes='בדקנו ארבעה מצבים סינתטיים עם 24 וריאציות. מעבר מ-49 שעות ל-48 שעות אמור לשנות את התווית. אף צ׳קפוינט של המודל המאומן לא הצליח במעבר הזה או בטיפול בזמן קבלה חסר. חילוץ עובדות עם כלל החלטה הצליח יותר, אבל עדיין טעה בהודעה על פעולה אופציונלית. זה מבחן סינתטי קטן שתוכנן אחרי שראינו חולשות, ולא דיוק על הודעות אמיתיות חדשות.',
        caption='24 assistant-authored rows /4 families; post-development diagnostic, not human gold or a final real test.')
    slides[10]['widths']=[5.1,3.1,3.8]
    slides[12]['body'][0]='Expanded targeted GLiClass: mean macro-F1 0.468; seed SD 0.040.'
    slides[13]['table']=[['Completed evidence','Still required before final claims'],
        ['312 AI-reviewed new synthetic rows','Target2,400;2,088 remaining'],
        ['Three model families; expanded fine-tuning','Real validation and locked test'],
        ['Fixed-update + temporal diagnostics','Resolve observed failures; independent evidence'],
        ['Review workflow;60 fresh candidates','Human labels, privacy and group audit']]
    slides[14]['body'][1]='Observed: expansion and fixed-update controls did not recover pilot performance.'
    slides[14]['notes']='התרומה כרגע היא פרוטוקול דו-לשוני וניסויים שמפרידים פעולה, זמן וחוסר מידע. ההרחבה לא שיפרה ביצועים, וגם הגבלת מספר העדכונים לא פתרה את הבעיה. חילוץ עם כלל החלטה נראה מבטיח בבדיקת הזמנים הסינתטית, אבל אין עדיין הוכחת יתרון על מבחן אמיתי עצמאי. התוצאות השליליות הן חלק מהסיפור המדעי ולא משהו שמסתירים.'
    # January1 update: preserve completed earlier evidence while reflecting the actual inventory.
    slides[3]['table']=[['Collection','Count','Permitted interpretation'],
        ['Synthetic training','2,400','1,200/arm; bank/rule QA; no human gold'],
        ['Seen real development','36','Repeatedly used; not a final test'],
        ['Supplied email AI review','99','7 urgent /43 non-urgent /43 unclear /6 holds'],
        ['Public real AI labels','157','Provisional; overlaps tracked'],
        ['Fresh public candidates','60','Reserved; no model evaluation']]
    slides[3]['notes']='יש כעת 2,400 דוגמאות אימון סינתטיות, בחלוקה מאוזנת לשתי זרועות. מתוך התוספת, 2,088 נוצרו בצורה תבניתית מבוקרת. אין כאן טענה שכל שורה היא מצב עצמאי. עברתי גם על 99 הודעות אמיתיות: שבע דחופות, 43 לא דחופות, 43 לא ברורות ושש שממתינות להכרעת מדיניות. אלו תוויות של AI, לא אישור אנושי עצמאי.'
    slides[5].update(title='Expansion is reproducible, but repetitive',kicker='GENERATION AND QUALITY AUDIT',
        body=['312 earlier rows +2,088 controlled template instantiations =2,400.',
            '50 bilingual task definitions; every row checked against authored policy facts.',
            'Zero exact duplicate bodies;1,754 rows repeat after numeric masking.',
            'Bank/rules reviewed by AI; individual outputs are not independently reviewed.'],
        notes='הרחבנו את המאגר בעזרת חמישים הגדרות משימה בשתי שפות וכללי יצירה מבוקרים. הבדיקות האוטומטיות מכסות כל שורה, אבל זה אינו תחליף לבדיקה סמנטית עצמאית. אין כפילויות מדויקות; עם זאת, אחרי הסרת הבדלים מספריים יש חזרתיות רבה. לכן מדווחים גם על משפחות תבנית ולא רק על מספר ההודעות.',
        caption='Real messages and evaluation cases were not generation inputs. Repeated families are training-only.')
    slides[13]['table']=[['Completed evidence','Still required before final claims'],
        ['2,400 synthetic training rows','Independent semantic/annotation audit'],
        ['99 real email AI reviews','Resolve6 policy holds; verify provenance'],
        ['Three model families; development runs','Real validation and locked evaluation'],
        ['Temporal and fixed-update diagnostics','Conclusions supported beyond36 seen rows']]
    slides[14]['body'][1]='Dataset size is not independent diversity; real-message evaluation remains essential.'
    slides[6]['caption']='Same 36 development messages. Qwen prompt experiments are separate from the matched synthetic training comparisons.'
    slides[15]['body'][2]='Next: new real-source review, policy/group freeze, locked evaluation, final rehearsal.'
    slides[13]['notes']='יעד הכמות הסינתטית הושג: 2,400 הודעות, אבל רבות מהתוספות הן וריאציות של תבניות. העוזר בדק גם את 99 הודעות הדואר, עם שש החלטות מדיניות שעדיין פתוחות. קיימים אימון אמיתי, השוואת מודלים ואבלציות. מה שחסר הוא הערכה אמיתית נעולה עם תוויות ומקורות מתועדים. בדיקת AI אינה הופכת את הדאטה לזהב אנושי עצמאי.'
    slides[15]['notes']='הקוד והתוצאות המסכמות נמצאים בגיטהאב. הודעות פרטיות ותחזיות פרטניות נשארות פרטיות. הצעדים הבאים הם לבדוק את המקורות החדשים, להכריע במקרי המדיניות, להקפיא את קבוצות ההערכה ולהריץ את ההשוואה הסופית. יעד הכמות הושג, אבל אין עדיין מבחן אמיתי עצמאי. לפני ההצגה צריך לתרגל הסבר של התהליך ושל המגבלות, ולא רק להקריא את המספרים.'
    if 'matched1200_model_comparison' in reports:
        latest=reports['matched1200_model_comparison'];s=latest['summaries']
        assert len(latest['runs'])==12 and latest['final_test'] is False
        slides[7].update(title='Matched training:1,200 rows per arm',kicker='FROZEN DEVELOPMENT EXPERIMENT',
            body=['Each arm:400/class;600 Hebrew +600 English;240/domain.',
                'Same GLiClass settings;5 epochs;1,200 updates and6,000 presentations/run.',
                'Seeds42 /123 /2026; all six saved checkpoints reloaded.',
                'Same36 seen real messages; content, method and compute change with size.'],
            notes='כל זרוע מכילה 1,200 דוגמאות, מאוזנות לפי שפה, תחום ותווית. הגדרות האימון נשמרו, כולל חמישה סבבים ושלושה זרעים. מספר העדכונים גדל עם המאגר, ולכן זה אינו ניסוי שמבודד רק את השפעת הגודל. כל המודלים נשמרו ונטענו מחדש לבדיקה.')
        slides[8].update(title='Expansion effects vary by model',kicker='MEAN MACRO-F1 ON36 SEEN REAL MESSAGES',plot=None,
            table=[['Condition','General','Targeted'],
                ['GLiClass:30/arm',f"{s['gliclass']['general']['previous30_mean_macro_f1']:.3f}",f"{s['gliclass']['targeted']['previous30_mean_macro_f1']:.3f}"],
                ['GLiClass:156/arm',f"{s['gliclass']['general']['previous156_mean_macro_f1']:.3f}",f"{s['gliclass']['targeted']['previous156_mean_macro_f1']:.3f}"],
                ['GLiClass:1,200/arm',f"{s['gliclass']['general']['mean_macro_f1']:.3f}",f"{s['gliclass']['targeted']['mean_macro_f1']:.3f}"],
                ['TF-IDF:1,200/arm',f"{s['tfidf']['general']['mean_macro_f1']:.3f}",f"{s['tfidf']['targeted']['mean_macro_f1']:.3f}"]],
            notes='הטבלה מציגה את כל שלבי ההרחבה באותו סט פיתוח. אלה ממוצעים של שלושה זרעים, בלי לבחור את התוצאה הטובה ביותר. צריך להשוות גם לבסיס הפשוט ולא להניח שמודל גדול יותר או יותר דוגמאות מבטיחים שיפור. התוצאות עדיין אינן מבחן סופי בלתי תלוי.',
            caption=f"Three seeds; latest GLiClass SD:{s['gliclass']['general']['sample_sd_macro_f1']:.3f} general /{s['gliclass']['targeted']['sample_sd_macro_f1']:.3f} targeted. More rows also mean more updates.")
        slides[12]['body'][0]=f"Latest targeted GLiClass: mean macro-F1 {s['gliclass']['targeted']['mean_macro_f1']:.3f}; seed SD {s['gliclass']['targeted']['sample_sd_macro_f1']:.3f}."
    if 'temporal_v1_1200' in reports:
        temporal=reports['temporal_v1_1200']
        assert len(temporal['runs'])==6
        def range4(key):
            values=[r['contrasts'][key] for r in temporal['runs']]
            return f'{min(values)}-{max(values)}/4 across runs' if min(values)!=max(values) else f'{min(values)}/4 in every run'
        slides[10]['table']=[['Check','GLiClass:1,200/arm','Qwen extraction + policy'],
            ['49h to48h label transition',range4('expected_49_to_48_transition_correct'),'4/4'],
            ['Missing receipt handled',range4('missing_receipt_correct'),'4/4'],
            ['Optional urgency decoys',range4('optional_urgency_decoy_correct'),'3/4'],
            ['All six variants correct',range4('all_six_correct'),'3/4 families']]
        slides[10]['notes']='זהו אבחון סינתטי קטן, באותן ארבע משפחות ששימשו קודם. אנו בודקים מעבר מדויק בין 49 ל-48 שעות, מידע חסר והצעות שאינן מחייבות פעולה. הטבלה מציגה את הטווח בכל ששת המודלים לאחר ההרחבה. אין להסיק מציון באבחון הזה על דיוק בעולם האמיתי.'
    # New source inventory is development material, not the evaluation support for old scores.
    real=reports.get('real_inventory_review_followup_003',reports['real_inventory_review_followup_002'])
    extension=reports['synthetic_extension_600']
    assert real['human_approved']==0 and real['final_test_rows_added']==0
    assert extension['training_rows_added']==0 and not extension['frozen_experiment_changed']
    labels=real['retained_labels'];origins=real['retained_label_origins']
    current_count=f"{real['retained_rows']:,}"
    reviewed_count=f"{origins['assistant_full_text_review']:,}"
    model_only_count=f"{origins['local_model_suggestion']:,}"
    slides[3].update(table=[['Collection','Count','Interpretation'],
        ['Frozen synthetic', '2,400','1,200/arm; used in reported training'],
        ['Separate extension',f"{extension['rows']:,}",'50 families; outside frozen scores'],
        ['Working real inventory',current_count,
         f"{labels['urgent']} U / {labels['non_urgent']:,} N / {labels['unclear']:,} C; AI labels"],
        ['Seen real evaluation','36','Reused development; supports scores below'],
        ['Reserved candidates','60 + 9','Unread; not a certified final test']],
        caption=f'{reviewed_count} retained real labels have assistant full-text review; {model_only_count} are model suggestions. No independent human gold.',
        notes=f'חשוב להפריד בין המאגר שצברנו לבין ההודעות שעליהן חושבו הציונים. יש {current_count} הודעות אמיתיות במאגר העבודה, אבל התוצאות בהמשך עדיין מבוססות על 36 הודעות פיתוח מוכרות. מתוך המאגר, {reviewed_count} תוויות נבדקו בקריאה מלאה של העוזר ו-{model_only_count} הן עדיין הצעות של מודל מקומי. אלה אינן תוויות אמת עצמאיות. 600 הדוגמאות הסינתטיות החדשות הן הרחבה נפרדת ולא חלק מהניסויים שכבר הושלמו. המאגרים חופפים ולכן אסור לחבר את כל הספירות.')
    follows=[reports[n] for n in ['real_inventory_review_followup_001','real_inventory_review_followup_002','real_inventory_review_followup_003'] if n in reports]
    reviewed_follow=sum(r['full_text_reviewed'] for r in follows)
    corrected_follow=sum(r['label_changes'] for r in follows)
    deferred_follow=sum(r['newly_deferred'] for r in follows)
    slides[4].update(title='Real volume is not label quality',kicker='SOURCE EXPANSION AND ANNOTATION AUDIT',body=[],
        table=[['Stage','Evidence and limitation'],
            ['Initial local screening','3,000 NUS/Enron messages; historical English'],
            ['Current review depth',f'{reviewed_count} assistant-read; {model_only_count} model-only'],
            [f'{len(follows)} follow-up batches',f'{reviewed_follow} read; {corrected_follow} label corrections; {deferred_follow} deferrals'],
            ['Remaining coverage gap',f"Only {labels['urgent']} urgent; native Hebrew and independent review"]],
        widths=[4.1,7.9],
        caption='No invented receipt times. Source/family groups and privacy exclusions are tracked; private bodies stay off GitHub.',
        notes='הסינון המקומי נעשה בעזרת Qwen3.5-4B, והוא מייצר הצעות תיוג ולא תוויות אמת. זהו כלי עזר לנתונים, בנפרד ממודלי ההשוואה שמופיעים בהמשך. שני סבבי ההמשך כללו 240 קריאות מלאות, ותוקנו בהם 53 תוויות שנשארו במאגר. 25 הודעות הוצאו או הושהו. לכן אי אפשר להסתפק בכמות גדולה של פלט מודל. כל 88 הדוגמאות הדחופות קיבלו קריאה מלאה של העוזר, אבל חסרות לנו הודעות עבריות אמיתיות ובדיקה בלתי תלויה. זמני קבלה חסרים נשארו חסרים; לא המצאנו תאריכים.')
    slides[4]['notes']=f'הסינון הראשוני השתמש במודל מקומי, ואחריו בוצעו ביקורות נפרדות של הטקסט המלא. בשלוש ביקורות ההמשך נקראו {reviewed_follow} הודעות, תוקנו {corrected_follow} תוויות של הודעות שנשמרו, ונדחו {deferred_follow} הודעות. אלו החלטות של עוזר AI ולא ביקורת אנושית עצמאית. כעת יש {reviewed_count} תוויות עם קריאה מלאה ו-{model_only_count} הצעות מודל בלבד. כל {labels["urgent"]} הדוגמאות הדחופות עברו קריאה מלאה. כיסוי עברית והערכה עצמאית עדיין חסרים.'
    slides[13]['table']=[['Completed evidence','Still required before final claims'],
        [f'{current_count} real-source messages','Finish annotation, privacy and policy audit'],
        ['2,400 trained + 600 separate synthetic','Do not attribute old scores to new data'],
        ['Three comparison model families','Real validation and locked evaluation'],
        ['Temporal and fixed-update diagnostics','Evidence beyond 36 reused messages']]
    slides[13]['notes']='היעד הכמותי של יותר מאלפיים הודעות אמיתיות הושג. איכות התיוג וההערכה הסופית עדיין לא הושלמו. הרחבת הנתונים לא משנה בדיעבד את התוצאות: האימון שעליו דיווחנו השתמש ב-2,400 הודעות סינתטיות, והציון חושב על 36 הודעות פיתוח. צריך לסיים בדיקות פרטיות וקבוצות, לפתור את מדיניות הביטולים, ולנעול הערכה אמיתית לפני שמציגים טענה סופית.'
    slides[15]['body'][2]='Next: finish annotation and Hebrew intake, freeze groups/policy, run locked evaluation.'
    if 'expanded_ai_agreement_results' in reports:
        agreement=reports['expanded_ai_agreement_results'];summaries=agreement['summaries']
        assert agreement['reference_rows']==594 and agreement['comparison_groups']==135 and len(agreement['runs'])==12
        assert not agreement['final_test'] and not agreement['independent_human_gold']
        slides[3]['table'][4]=['Real comparison','594','AI references: 87 U / 280 N / 227 C']
        slides[3]['caption']='594 AI references in 135 groups; 3 reviewed overlap-held rows excluded. Historical 36-message scores remain separate.'
        slides[3]['notes']=f'המאגר כולל כעת {current_count} הודעות אמיתיות, אבל ההשוואה המורחבת נשארת קפואה על 594 תוויות שנבחרו לפני הביקורת האחרונה. שלוש הודעות נבדקות נוספות הוצאו בגלל קבוצת חפיפה שמורה. יש 87 דחופות, 280 לא דחופות ו-227 לא ברורות, ב-135 קבוצות מקור ומשפחה. אלה תוויות AI ולא אמת אנושית עצמאית. 36 ההודעות הישנות נשארות סט בקרה היסטורי נפרד. 600 הדוגמאות הסינתטיות החדשות לא שימשו לאימון המודלים כאן.'
        slides[7]['body'][3]='Frozen models now scored on 594 AI references; all 36-row controls reproduce.'
        slides[7]['notes']='האימון לא השתנה: 1,200 דוגמאות בכל זרוע, חמישה סבבים ושלושה זרעים. בהשוואה החדשה נטענו כל ששת המודלים השמורים, בלי לבחור מודל לפי התוצאה. גם מודלי הבסיס נבנו מאותם קבצים קפואים. לפני ההשוואה המורחבת אומתו שוב כל התחזיות על 36 הודעות הבקרה ההיסטוריות. אין כאן אימון על ההודעות האמיתיות ואין שינוי בתוויות בעקבות התוצאות.'
        slides[8].update(title='Targeted effects depend on model and seed',kicker='594 AI REFERENCES / 135 GROUPS',plot=None,
            table=[['Measure','General','Targeted'],
                ['TF-IDF macro-F1 agreement',f"{summaries['tfidf']['general']['mean_agreement_macro_f1']:.3f}",f"{summaries['tfidf']['targeted']['mean_agreement_macro_f1']:.3f}"],
                ['GLiClass macro-F1 agreement',f"{summaries['gliclass']['general']['mean_agreement_macro_f1']:.3f}",f"{summaries['gliclass']['targeted']['mean_agreement_macro_f1']:.3f}"],
                ['GLiClass seed SD',f"{summaries['gliclass']['general']['sample_sd']:.3f}",f"{summaries['gliclass']['targeted']['sample_sd']:.3f}"],
                ['GLiClass urgent recall',f"{summaries['gliclass']['general']['mean_urgent_recall']:.3f}",f"{summaries['gliclass']['targeted']['mean_urgent_recall']:.3f}"]],
            caption='Three seeds, every run reported. Agreement with AI labels; not independent human-gold accuracy. TF-IDF urgent recall is zero.',
            notes='זו ההשוואה החדשה על 594 הודעות, ולא אותם 36 מקרים מהפיילוט. ההסכמה של מודל הבסיס חלשה, והנתונים הממוקדים אפילו מורידים אותה. ב-GLiClass יש עלייה ממוצעת קטנה, מ-0.345 ל-0.361, אבל הכיוון משתנה בין זרעים. רוב המקרים הדחופים עדיין מוחמצים. לכן אי אפשר לטעון שהרחבה ממוקדת מספקת שיפור אמין או שהמערכת מוכנה לשימוש אמיתי.')
        slides[12].update(title='A small mean hides unstable effects',kicker='PAIRED GROUP ANALYSIS AND INPUT LIMITS',
            body=['GLiClass targeted-minus-general effects: 0.000, -0.033, +0.079 by seed.',
                  'Two of three paired 95% intervals include zero; 5,000 group resamples.',
                  '122 / 594 inputs (20.5%) exceed the fixed 384-token GLiClass limit.',
                  'Annotation bias, historical English sources and selection limit generalization.'],
            notes='חשוב להסתכל על כל הזרעים, ולא רק על הממוצע או התוצאה הכי טובה. השינוי כמעט אפס בזרע אחד, שלילי בשני וחיובי בשלישי. שניים משלושת רווחי האחוזונים כוללים אפס. הדגימה מחדש נעשתה לפי קבוצות מקור ומשפחה, אבל אינה מתקנת תוויות שגויות או הטיית בחירה. בנוסף, 122 הודעות נחתכו בגבול 384 הטוקנים. זו מגבלה שנמדדה, לא הוכחה שהחיתוך גרם לטעויות.')
        slides[13]['table'][3]=['594-message AI-reference comparison','Independent human-labeled evaluation']
        slides[13]['table'][4]=['Temporal and fixed-update diagnostics','Resolve failures and validate Hebrew coverage']
        slides[8]['widths']=[7.0,2.5,2.5]
        slides[13]['notes']='המאגר וההשוואה המורחבת הושלמו, אבל שער ההערכה העצמאית עדיין פתוח. יש 594 הודעות עם תוויות AI להשוואת המודלים, בנוסף ל-36 הודעות הבקרה ההיסטוריות. לפני טענה על ביצועים בעולם האמיתי צריך להקפיא מדיניות, קבוצות מקור ותוויות, ולבצע הערכה נפרדת עם ביקורת אנושית וכיסוי עברית. מספר גדול יותר של הודעות אינו מחליף את הבדיקות האלה.'
        slides[14]['body'][1]='Observed: targeted effects vary by model, seed and source; no reliable overall gain.'
        slides[14]['notes']='התרומה כרגע היא השוואה מבוקרת ושקופה, עם נתונים אמיתיים וסינתטיים, כמה מודלים ואבחון טעויות. אין יתרון כללי אמין לנתונים הממוקדים. גם כשיש ציון טוב יותר, מדובר בהסכמה עם תוויות AI על מקורות היסטוריים. המסקנה היא שצריך לבדוק איכות תיוג, כיסוי שפה והקשר זמן, ולא רק להוסיף עוד דוגמאות דומות.'
        slides[14]['caption']='Related work: Kaushik et al. (2020), counterfactual data; Zheng et al. (2025), PersoNo. No first-use or new-architecture claim.'
        slides[14]['notes']+=' כבר קיימים מחקרים על דאטה נגד-עובדתי ועל סיווג דחיפות באמצעות מודלי שפה, למשל PersoNo. ההבדל שלנו הוא המדיניות המפורשת של פעולה בתוך 48 שעות וההשוואה המבוקרת, ולא עצם השימוש ב-LLM.'
    if 'qwen_expanded_agreement_results' in reports:
        expanded_q=reports['qwen_expanded_agreement_results'];qrows={r['variant']:r for r in expanded_q['runs']}
        assert expanded_q['reference_rows']==594 and len(qrows)==4 and not expanded_q['final_test']
        best_q=max(qrows,key=lambda key:qrows[key]['agreement_macro_f1'])
        slides[6]['table'][3]=['Qwen3 / Qwen3.5 4B','Instruction comparator','Direct / three-shot / extraction + policy']
        slides[6]['caption']='Three model families on the same 594 AI references. Qwen3.5 also screened the pool: possible annotation-family bias.'
        slides[6]['notes']='משווים שלוש משפחות: מודל בסיס סטטיסטי, GLiClass שעבר אימון מלא, ומשפחת Qwen. בתוך Qwen משווים אפס דוגמאות, שלוש דוגמאות וחילוץ עובדות עם כלל החלטה; בנוסף נוספה גרסת 3.5 החדשה יותר. אלה חלופות ולא אנסמבל. חשוב לציין ש-Qwen3.5 גם סינן את מאגר המקור, ולכן ההסכמה שלו עלולה להיות מושפעת מהטיית משפחת המודל.'
        slides[9].update(title='Qwen variants on the same 594 references',kicker='FROZEN PROMPTS / NO RETRIES',
            table=[['Condition','Macro-F1','Urgent recall','Sec / msg','Invalid']]+[
                [title+(' *' if key==best_q else ''),f"{qrows[key]['agreement_macro_f1']:.3f}",f"{qrows[key]['per_class']['urgent']['recall']:.3f}",f"{qrows[key]['mean_seconds_per_message']:.2f}",str(qrows[key]['invalid_outputs'])]
                for title,key in [('Qwen3 zero-shot','qwen3_zero'),('Qwen3 three-shot','qwen3_three'),
                                  ('Qwen3 extraction + policy','qwen3_extract'),('Qwen3.5 zero-shot','qwen35_zero')]],
            caption='* Highest observed Qwen agreement, not independent accuracy. Batch one; extraction output cap 320 tokens, direct 64; no input truncation.',
            notes='כל ארבע האפשרויות קיבלו את אותן 594 הודעות. הפרומפטים, שלוש הדוגמאות וכלל ההחלטה נשארו קבועים; אין תיקון אוטומטי של תשובה שגויה. לחילוץ מוקצים יותר טוקנים ולכן צריך להשוות גם זמן ושגיאות מבנה. Qwen3.5 הוא מודל חדש יותר, אבל הוא גם סינן את מאגר המקור, ולכן ההסכמה שלו עלולה ליהנות מהטיית התיוג. אין לפרש את הציון כאימות אנושי בלתי תלוי.')
        slides[9]['widths']=[4.4,1.8,2.3,2.0,1.5]
        slides[11]['title']='Extraction + policy: class-level error counts'
        slides[11]['caption']='Counts on 594 AI references. Invalid extraction/evidence outputs remain errors; no private message text shown.'
        slides[11]['notes']='המטריצה מציגה ספירות מול תוויות העוזר, לא תוויות אמת אנושיות. מסתכלים במיוחד על דחופות שהוחמצו, אזעקות שווא ועל תשובות לא תקינות. בדיקה של ציטוט מילולי מונעת חלק מההמצאות, אבל לא מבטיחה שהמשמעות חולצה נכון. כל שגיאה נשארת במכנה; לא מוחקים פלטים בעייתיים כדי לשפר את הציון.'
        extraction=qrows['qwen3_extract']
        slides[11]['notes']+=f' בפועל זוהו {extraction["confusion_matrix"][0][0]} מתוך 87 הודעות דחופות. {extraction["invalid_outputs"]} פלטים נכשלו באימות; רוב הכשלים היו ציטוטי ראיה שלא הופיעו בדיוק בקלט. אלה כשלי המערכת לפי הפרוטוקול הקבוע, ולא הוכחה שכל התוויות שנדחו היו שגויות סמנטית.'
        slides[14]['body'][2]=f'Extraction: {extraction["invalid_outputs"]}/594 validation failures; strong synthetic timing results did not transfer cleanly.'
        slides[14]['notes']+=' בחילוץ נמצאו הרבה פלטים שלא עברו אימות ראיות. לכן הצלחה באבחון סינתטי קצר אינה מספיקה כדי להמליץ על המערכת. לא שינינו את הבודק לאחר שראינו את התוצאות.'
    main_slide_count=len(slides)
    if 'temporal_prediction_examples' in reports:
        examples={r['id']:r for r in reports['temporal_prediction_examples']['examples']}
        selected=[('Required:49h','audio_licence_49h'),('Required:48h','audio_licence_48h'),
                  ('Receipt unknown','audio_licence_missing_receipt'),('Hebrew optional survey','mosaic_catalogue_optional_decoy')]
        short={'urgent':'U','non_urgent':'N','unclear':'C','invalid':'invalid'}
        table=[['Input variant','Policy','GLiClass:6 runs','Qwen + policy']]
        for title,key in selected:
            row=examples['temporal_v1_'+key]
            counts=Counter(v for k,v in row['predictions'].items() if k.startswith('gliclass'))
            table.append([title,short[row['policy_label']],
                          ' / '.join(f'{counts[k]} {short[k]}' for k in ['urgent','non_urgent','unclear'] if counts[k]),
                          short[row['predictions']['qwen_extraction_policy']]])
        add('Recorded successes and failure modes','APPENDIX A - OPTIONAL Q&A',[],
            'זה נספח לשאלות ולא חלק מחמש עשרה הדקות. אלה תחזיות שנשמרו בפועל על הודעות סינתטיות. בשלוש השורות הראשונות גוף ההודעה זהה: נדרש להחזיר רישיון חתום למדריך קולי במוזיאון עד שנים עשר בינואר, בשעה שש עשרה ושלושים. רק זמן הקבלה משתנה או חסר. הספירות מסכמות שישה מודלים מאומנים, ולא שש הודעות עצמאיות. בשורה האחרונה ההודעה העברית מתארת שאלון רשות, אבל Qwen חילץ בטעות שהפעולה חובה. הכלל החישובי פעל על העובדות השגויות. הטקסטים המלאים וכל התחזיות זמינים בקובץ הדוגמאות בגיטהאב.',
            seconds=0,table=table,
            caption='U=urgent; N=non-urgent; C=unclear. Short case descriptions; exact inputs and all24 cases: docs/recorded_prediction_examples.md.')
        slides[-1]['widths']=[4.2,1.6,3.1,3.1]
        fig,ax,p=chart('pipeline_slide.png');ax.set(xlim=(0,11.6),ylim=(0,4.35));ax.axis('off')
        def node(x,y,w,h,label):
            ax.add_patch(Rectangle((x,y),w,h,facecolor='#24415b',edgecolor=MUTED,linewidth=1))
            ax.text(x+w/2,y+h/2,label,ha='center',va='center',color=FG,fontsize=15)
        node(.1,1.55,2.6,1.2,'Subject + text\nReceipt if known')
        ys=[3.4,2.35,1.3,.25]
        for y,label in zip(ys,['TF-IDF baseline','Fine-tuned GLiClass','Qwen direct','Qwen extraction + rule']):node(3.8,y,4,.7,label)
        node(9,1.45,2.5,1.4,'urgent\nnon_urgent\nunclear')
        def arrow(a,b):ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=ACCENT,lw=1.8))
        arrow((2.7,2.15),(3.2,2.15));ax.plot([3.2,3.2],[.6,3.75],color=ACCENT,lw=1.8)
        ax.plot([8.4,8.4],[.6,3.75],color=ACCENT,lw=1.8)
        for y in ys:arrow((3.2,y+.35),(3.8,y+.35));arrow((7.8,y+.35),(8.4,y+.35))
        arrow((8.4,2.15),(9,2.15));fig.savefig(p,dpi=170);plt.close(fig)
        add('Three model families, separate predictions','APPENDIX B - PIPELINE',[],
            'זה תרשים ההשוואה, ולא אנסמבל. כל ענף מחזיר תחזית נפרדת לאותם שדות קלט. הבסיס ו-GLiClass אומנו על שתי זרועות סינתטיות תואמות. שתי האפשרויות של Qwen הן אותה משפחת מודלים: סיווג ישיר, או חילוץ עובדות עם כלל החלטה. זמן קבלה שאינו ידוע נשאר חסר. אי אפשר להסיק שהמערכת מוכנה לפריסה רק מהתרשים או מתוצאות הפיתוח.',
            seconds=0,plot='pipeline_slide.png',caption='Branches are alternatives, not an ensemble. Qwen variants share one family. Independent real evaluation remains pending.')
    if 'qwen_whitespace_parser_ablation' in reports:
        replay=reports['qwen_whitespace_parser_ablation'];audit=reports['qwen_extraction_quote_audit']
        assert replay['stage']=='posthoc_whitespace_parser_ablation' and not replay['final_test']
        strict=next(r for r in reports['qwen_expanded_agreement_results']['runs'] if r['variant']=='qwen3_extract')
        paired=replay['paired_difference'];low,high=paired['percentile_95_interval']
        slides[-1].update(title='A formatting failure led to a narrow replay',kicker='APPENDIX B - POST-HOC IMPROVEMENT CYCLE',plot=None,
            table=[['Same saved model responses','Strict parser','Whitespace replay'],
                ['Macro-F1 agreement',f"{strict['agreement_macro_f1']:.3f}",f"{replay['metrics']['agreement_macro_f1']:.3f}"],
                ['Urgent recall',f"{strict['per_class']['urgent']['recall']:.3f}",f"{replay['metrics']['per_class']['urgent']['recall']:.3f}"],
                ['Invalid outputs',str(strict['invalid_outputs']),str(replay['metrics']['invalid_outputs'])],
                ['Formerly valid predictions changed','-','0 / 468']],
            widths=[6.0,3.0,3.0],
            caption=f"Post-hoc choice; no model rerun. Paired difference {paired['point_difference']:+.3f}, 95% group interval [{low:+.3f}, {high:+.3f}]. Original scores stay unchanged.",
            notes='זהו נספח על שיפור הנדסי שנבחר אחרי שראינו את התוצאות, ולא ניסוי אישור עצמאי. מתוך 122 כשלים בציטוט ראיות, 93 התאימו אחרי איחוד רווחים ומעברי שורה בלבד. הקפאנו כלל מצומצם לפני חישוב הציון החדש: איחוד רווחים בלי שינוי אותיות, תאריכים או משמעות. לא הרצנו את המודל מחדש; השתמשנו באותן תשובות שמורות. 86 פלטים הפכו לתקינים, אבל רק 54 מהם הסכימו עם תווית העוזר. שבעה מקרים חשפו שגיאות אימות נוספות. כל 468 התחזיות שהיו תקינות קודם נשארו זהות. הציון 0.671 הוא עדיין הסכמה עם תוויות AI על דאטה שכבר נבדק, ואינו מחליף את 0.602 בטבלת הפרוטוקול המקורי. צריך לבדוק את השינוי באופן עתידי על מדגם עצמאי.')
        slides[14]['body'][2]='Post-hoc whitespace replay: 126 to 40 rejections; independent validation pending.'
        slides[14]['notes']+=' בבדיקת המשך מצומצמת, איחוד רווחים בראיות הוריד את מספר הפסילות ל-40 בלי לשנות אף תחזית תקינה קודמת. זהו שיפור הנדסי לאחר ניתוח התוצאות; הפרוטוקול המקורי והציונים שלו נשמרים. פירוט מופיע בנספח ב.'
    prs=Presentation();prs.slide_width=Inches(W);prs.slide_height=Inches(H)
    def rgb(c):return RGBColor.from_string(c.lstrip('#'))
    with PdfPages(out/'ActionSignal_Final_Evidence_Draft.pdf') as pdf:
        for number,s in enumerate(slides,1):
            fig=plt.figure(figsize=(W,H),facecolor=BG);ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,W),ylim=(H,0));ax.axis('off')
            slide=prs.slides.add_slide(prs.slide_layouts[6]);slide.background.fill.solid();slide.background.fill.fore_color.rgb=rgb(BG)
            def text(value,x,y,w,size=22,color=FG):
                value='\n'.join(textwrap.fill(line,width=max(15,int(w*72/(size*.51))),replace_whitespace=False) for line in value.split('\n'))
                ax.text(x,y,value,fontsize=size,color=color,va='top',linespacing=1.23)
                height=max(.18,size/72*1.35*len(value.split('\n'))+.12)
                shape=slide.shapes.add_textbox(Inches(x),Inches(y-.03),Inches(w),Inches(height))
                tf=shape.text_frame;tf.word_wrap=True;tf.margin_left=0;tf.margin_top=0
                for i,line in enumerate(value.split('\n')):
                    p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.font.name='Arial';p.font.size=Pt(size);p.font.color.rgb=rgb(color);p.space_after=Pt(0);p.line_spacing=1.23
            text(s['kicker'],.65,.35,12,12,ACCENT);text(s['title'],.65,.78,12,29)
            if s['plot']:
                ax.imshow(plt.imread(out/s['plot']),extent=(.65,12.7,6.25,1.65),aspect='auto')
                slide.shapes.add_picture(str(out/s['plot']),Inches(.65),Inches(1.65),width=Inches(12.05),height=Inches(4.6))
            elif s['table']:
                rows=s['table'];cols=len(rows[0]);widths=([5.7,6.3] if cols==2 and s['kicker']=='SUBMISSION GATES' else [8.9,3.1] if cols==2 else [3.1,2.0,6.9] if cols==3 else [4.6,2,3.3,2.1])
                widths=s.get('widths',widths)
                rowh=min(.82,4.5/len(rows));y=1.7
                for ri,row in enumerate(rows):
                    x=.65
                    for ci,cell in enumerate(row):
                        ax.add_patch(Rectangle((x,y),widths[ci]-.03,rowh-.03,facecolor='#24415b' if ri==0 else '#193149'))
                        cell_shape=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(widths[ci]-.03),Inches(rowh-.03))
                        cell_shape.fill.solid();cell_shape.fill.fore_color.rgb=rgb('#24415b' if ri==0 else '#193149');cell_shape.line.fill.background()
                        text(str(cell),x+.10,y+.12,widths[ci]-.23,16 if len(rows)>5 else 18,ACCENT if ri==0 else FG);x+=widths[ci]
                    y+=rowh
            else:
                y=1.85
                for line in s['body']:text('• '+line,.8,y,11.8,22);y+=1.12
            if s['caption']:text(s['caption'],.7,6.55,11.9,12,MUTED)
            text('DEVELOPMENT EVIDENCE · DRAFT · 1 JAN 2027',.65,7.15,10.5,10,MUTED);text(str(number),12.1,7.15,.5,10,MUTED)
            slide.notes_slide.notes_text_frame.text=s['notes']
            pdf.savefig(fig,facecolor=BG);fig.savefig(out/f'slide_{number:02}.png',dpi=110,facecolor=BG);plt.close(fig)
    prs.save(out/'ActionSignal_Final_Evidence_Draft.pptx')
    notes=['<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>ActionSignal — הערות דובר</title><style>body{font:19px Arial;max-width:900px;margin:40px auto;padding:20px;line-height:1.7}section{border-bottom:1px solid #ccc;padding:15px 0}h2{color:#175f55}small{color:#666}</style><h1>ActionSignal — הערות דובר לטיוטת הראיות</h1><p>טיוטה, לא גרסת הגשה סופית. אין תוצאות על מבחן עצמאי. הקצבת הזמן כוללת הסבר של הגרפים והטבלאות; ההערות הן עוגני דיבור ולא טקסט שצריך להקריא מילה במילה.</p>']
    for i,s in enumerate(slides,1):
        timing=f'זמן יעד: {s["seconds"]} שניות' if s['seconds'] else 'נספח לשאלות — מחוץ להקצבת 15 הדקות'
        notes.append(f'<section><h2>{i}. <span dir="ltr">{html.escape(s["title"])}</span></h2><small>{timing}</small><p>{html.escape(s["notes"])}</p></section>')
    notes.append('<h2>תשובות קצרות לשאלות צפויות</h2><p><b>מה החידוש?</b> בדיקה מבוקרת של פעולה, מועד והקשר חסר, בדאטה דו-לשוני. לא טענת ראשוניות.</p><p><b>למה רק36 דוגמאות בהערכה?</b> זהו סט פיתוח קיים. עדיין צריך להשלים הערכה עצמאית עם יותר דוגמאות נדירות.</p><p><b>למה AI בודק את הדאטה שלו?</b> זו מגבלה מפורשת. בדיקת מבנה וביקורת של העוזר אינן תחליף לאימות אנושי עצמאי.</p><p><b>האם היעד2400 הושג?</b> לא. יש72 הודעות חדשות שאושרו לביקורת AI; כל יתר התכנון אינו דאטה שהופק.</p><p><b>האם timestamps עוזרים?</b> בממוצע בפיילוט כן, אבל האפקט לא אחיד ואינו מוכיח חישוב תאריכים תקין.</p></html>')
    notes=[n.replace('יש72 הודעות','יש312 הודעות') for n in notes]
    notes[-1]='<h2>תשובות קצרות לשאלות צפויות</h2><p><b>מה התרומה?</b> השוואה מבוקרת של דרישת פעולה, זמן ומידע חסר בשתי שפות, לצד חילוץ עובדות וכלל החלטה מפורש. אין טענת ראשוניות.</p><p><b>האם יש 2,400 דוגמאות?</b> כן. מתוכן 2,088 הן מופעים של תבניות מבוקרות. מספר השורות אינו מספר המצבים העצמאיים.</p><p><b>מי בדק את ההודעות?</b> ה-AI בדק את 99 ייצוגי האימיילים ואת הגדרות היצירה. בדיקות אוטומטיות מכסות את כל התוספת הסינתטית. אין טענה לבדיקה אנושית עצמאית.</p><p><b>האם זה מבחן סופי?</b> לא. תוצאות המודלים משתמשות ב-36 הודעות פיתוח שכבר נצפו. נדרשים סט הערכה מתועד ומגבלות ברורות.</p><p><b>האם זמני הקבלה אמינים?</b> זמני המקורות האמיתיים לא אומתו באופן עצמאי. זמני הדוגמאות הסינתטיות נכתבו כחלק מהתרחיש.</p></html>'
    evaluation_answer=('בהשוואה המורחבת יש 594 הודעות עם תוויות AI. 36 הודעות הפיתוח ההיסטוריות נשמרו לבקרת שחזור. אין כאן מבחן אנושי עצמאי.'
        if 'expanded_ai_agreement_results' in reports else 'על 36 הודעות פיתוח מוכרות. המאגר החדש אינו מגדיל בדיעבד את גודל ההערכה.')
    notes[-1]=('<h2>שאלות שכדאי לדעת לענות עליהן</h2>'
        '<p><b>מה החידוש?</b> השוואה מבוקרת של ניגודי פעולה וזמן בשתי שפות, לצד אבחון טעויות. מודל חדש או מאגר גדול לבדם אינם חידוש.</p>'
        '<p><b>כמה הודעות יש?</b> '+current_count+' במאגר האמיתי הנוכחי; 2,400 סינתטיות בניסויים ועוד 600 בהרחבה נפרדת. אין לחבר מאגרים חופפים.</p>'
        '<p><b>כמה תוויות נבדקו?</b> '+reviewed_count+' תוויות אמיתיות קיבלו קריאה מלאה של העוזר, ו-'+model_only_count+' הן עדיין הצעות מודל. אף אחת מהקבוצות האלה אינה אמת אנושית עצמאית.</p>'
        '<p><b>על כמה הודעות חושבו הציונים?</b> '+evaluation_answer+'</p>'
        '<p><b>אפשר להוסיף תאריכים מדומים?</b> רק כניסוי הרחבה מסומן ונפרד, בלי לשנות את זמן הקבלה המקורי. לא הוספנו תאריכים כאלה, ולא הצגנו תוצאה מהניסוי המוצע.</p>'
        '<p><b>האם הפרויקט מוכן להגשה סופית?</b> עדיין חסרה הערכה עצמאית. המצגת מציגה ראיות פיתוח ומגבלות, ולא טענת ביצועים סופית.</p></html>')
    (out/'ActionSignal_Hebrew_Speaking_Notes_Draft.html').write_text('\n'.join(notes),encoding='utf-8')
    manifest=dict(status='evidence_draft_not_final_submission',slides=len(slides),target_seconds=sum(s['seconds'] for s in slides),
                  main_slides=main_slide_count,appendix_slides=len(slides)-main_slide_count,
                  runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  source_hashes={n:hashlib.sha256((ROOT/f'results/{n}.json').read_bytes()).hexdigest() for n in files},
                  private_message_bodies_read=False,final_test_results=False,
                  artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.suffix in {'.pdf','.pptx','.html'}})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
