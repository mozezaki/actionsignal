# ActionSignal: presentation preparation

Use the latest saved English slides with the Hebrew speaking notes. The main talk is 16 slides and 15 minutes; the two appendices are for questions. All four Qwen variants completed on the 594 AI references. The presentation remains an evidence draft because the independent final-evaluation gates are unfinished.

## A practical 45-minute preparation session

1. **Five minutes: verify the three data counts.** The working inventory has 2,698 real-source messages. Synthetic material has 2,400 frozen training rows plus 600 unused extension candidates. The larger model comparison uses only 594 fixed AI references. These are different quantities; do not add snapshots or treat every collected message as an evaluated case.
2. **Ten minutes: explain the method aloud.** Start with the 48-hour action policy, then explain general versus targeted synthetic training, matched arm sizes, three training seeds, and the separate Qwen prompt variants. Explain one required-action example and one optional urgency decoy.
3. **Fifteen minutes: rehearse the main slides with a timer.** Speak from the notes rather than reading the table. Spend the most time on the comparison, class errors and what the results mean. Skip the appendices during the timed talk.
4. **Ten minutes: practice the questions below.** Use the actual evidence, including negative findings. Do not claim deployment readiness, independently verified accuracy or invented receipt metadata.
5. **Five minutes: prepare the demo and backup.** Run the CPU example once. Keep the PDF, PPTX, Hebrew notes and recorded synthetic prediction examples available locally. A successful demo case shows execution, not model quality.

## CPU demo on Daniel's Windows computer

```powershell
Set-Location 'C:\Users\danie\Documents\ChatGPT\Finance LLM'
.\.venv\Scripts\python.exe src/predict_notification.py --input data/examples/demo_notification.json
```

Both frozen arms previously returned `non_urgent` for the authored payment-confirmation example. Use the [public demo instructions](public_inference_demo.md) for a fresh environment. It does not require an API key or a GPU. Do not open a private mailbox, real-message CSV or model response log on the presentation screen. Use the [recorded synthetic cases](recorded_prediction_examples.md) to show measured successes and failures without exposing private text.

## Answers to practice in Hebrew

**מה הבעיה?** סיווג הודעות לפי הצורך של הנמען לפעול בתוך 48 שעות, עם קטגוריה נפרדת כשאין מספיק מידע. נושא רפואי או כספי לבדו לא הופך הודעה לדחופה.

**מה החידוש?** לא המצאתי סיווג הודעות באמצעות LLM. בדקתי באופן מבוקר האם דוגמאות סינתטיות שמפרידות בין פעולה, זמן וחוסר מידע משפרות את הסיווג, והשוויתי גם בדיקות זמן נפרדות. היתרון הכללי של האימון הממוקד לא הוכח.

**האם אימנת מודל באמת?** כן. GLiClass עבר עדכון של כל המשקולות בשתי זרועות אימון תואמות, בשלושה זרעים. Qwen נבדק בנפרד באמצעות פרומפטים קבועים; זו אינה טענה שעבר אימון נוסף.

**מי תייג את ההודעות האמיתיות?** במאגר הנוכחי יש 706 תוויות עם קריאה מלאה של עוזר AI ו-1,992 הצעות מודל. אלו לא תוויות אמת אנושיות עצמאיות. ההשוואה על 594 הודעות מודדת הסכמה עם תוויות העוזר, וההטיה הזו היא מגבלה מרכזית.

**למה לא להמציא תאריכי קבלה?** אפשר לבנות ניסוי נפרד עם הקשר זמן מדומה ולדווח עליו ככזה. זה לא משחזר את התאריך האמיתי ולא מגדיל את מספר ההודעות האמיתיות. במאגר הנוכחי לא הוספנו תאריכים מומצאים.

**למה macro-F1 ולא רק accuracy?** המחלקות לא מאוזנות. macro-F1 נותן משקל שווה לציון של כל מחלקה. בנוסף מציגים recall של דחופות, כי החמצת הודעה דחופה יכולה להיות משמעותית גם כשהציון הכולל עולה.

**למה המודל המאומן חלש יחסית?** זו תוצאה שצריך להציג, לא להסתיר. פער בין הסינתטי למקורות ההיסטוריים והטיית התיוג הם הסברים אפשריים. נמדד גם חיתוך של 122 מתוך 594 הודעות בגבול 384 טוקנים, אבל לא בודדנו בניסוי את הסיבה לכל שגיאה.

**האם זו מערכת מוכנה לשימוש?** לא. יש קוד, אימון, השוואות ואבחון טעויות. הערכה עצמאית, כיסוי עברית ומדיניות הביטולים עדיין לא הושלמו. אי אפשר להפוך ציון פיתוח לטענת אמינות בעולם האמיתי.

## Before submission

Check that the README, slides and aggregate results show the same completed experiments. Keep the distinction between achieved work and unfinished gates visible. Confirm cancellation policy, feasible independent evaluation and the final artifact package before claiming the project is submission-ready. The [final checklist](ActionSignal_Final_Checklist.md) remains authoritative.
