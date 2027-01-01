import csv,io,json,re,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from build_real_scale_review import render

class ReviewPageTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'),'Node is required for offline review-page behavior check')
    def test_safe_embedding_and_explicit_review_export(self):
        rows=[dict(id='fixture-a',source='Fictional fixture',source_group='a',similarity_family='a',subject='</script><script>bad()</script>',text='=This fictional task is pending.',label='unclear',label_origin='fixture',reason='No deadline.'),dict(id='fixture-b',source='Fictional fixture',source_group='b',similarity_family='b',subject='Receipt',text='The fictional payment is complete.',label='non_urgent',label_origin='fixture',reason='Completed.')]
        html=render(rows,'fixturehash')
        self.assertNotIn('</script><script>bad()',html)
        data=re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1)
        self.assertEqual(json.loads(data),rows)
        js=re.search(r'</script><script>(.*?)</script>',html,re.S).group(1)
        mock='''const elements={};function element(){return {value:'',textContent:'',appendChild(){},addEventListener(){},click(){}}}global.document={getElementById(id){return elements[id]||(elements[id]=element())},createElement(){return element()}};document.getElementById('data').textContent=DATA;global.localStorage={getItem(){return null},setItem(){}};global.alert=(m)=>{throw new Error(m)};let blob;global.Blob=class{constructor(parts){this.content=parts.join('')}};global.URL={createObjectURL(b){blob=b;return 'mock'},revokeObjectURL(){}};global.setTimeout=()=>{};'''.replace('DATA',json.dumps(data))
        actions="document.getElementById('export').onclick();const initial=blob.content;document.getElementById('decision').value='unclear';document.getElementById('save').onclick();document.getElementById('export').onclick();process.stdout.write(JSON.stringify({initial,reviewed:blob.content}));"
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'fixture.js';path.write_text(mock+js+actions,encoding='utf-8')
            run=subprocess.run(['node',str(path)],capture_output=True,text=True,encoding='utf-8',check=True)
        result=json.loads(run.stdout)
        initial=list(csv.DictReader(io.StringIO(result['initial'].lstrip('\ufeff'))));reviewed=list(csv.DictReader(io.StringIO(result['reviewed'].lstrip('\ufeff'))))
        self.assertTrue(all(r['human_label']=='' for r in initial))
        self.assertEqual(reviewed[0]['human_label'],'unclear');self.assertEqual(reviewed[1]['human_label'],'')
        self.assertTrue(initial[0]['text'].startswith("'="))
        self.assertTrue(all(r['training_eligible']=='false' and r['final_test_eligible']=='false' for r in reviewed))
