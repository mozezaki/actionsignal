import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from build_current_real_review import compatible_legacy
from build_real_scale_review import render


class CurrentReviewTests(unittest.TestCase):
    def test_only_unchanged_text_and_subject_can_reuse_decisions(self):
        old=[dict(id='same',text='Same text',subject='Same'),dict(id='changed',text='Old',subject='Same'),dict(id='removed',text='Gone',subject='Same')]
        new=[old[0],dict(id='changed',text='New',subject='Same')]
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'old.jsonl'
            path.write_text(''.join(json.dumps(r)+'\n' for r in old),encoding='utf-8')
            self.assertEqual(compatible_legacy(new,path)['ids'],['same'])

    @unittest.skipUnless(shutil.which('node'),'Node required for browser-state migration test')
    def test_old_explicit_decision_survives_but_suggestion_is_not_a_decision(self):
        rows=[dict(id='same',source='Fixture',subject='Same',text='Fictional text',label='unclear',label_origin='local_model_suggestion'),dict(id='new',source='Fixture',subject='New',text='Another fictional text',label='urgent',label_origin='local_model_suggestion')]
        html=render(rows,'current',[dict(hash='old',ids=['same'])])
        data=re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1)
        js=re.search(r'</script><script>(.*?)</script>',html,re.S).group(1)
        mock='''const elements={};function element(){return {value:'',textContent:'',appendChild(){},addEventListener(){}}}global.document={getElementById(id){return elements[id]||(elements[id]=element())},createElement(){return element()}};document.getElementById('data').textContent=DATA;global.localStorage={getItem(k){return k.endsWith('-old')?JSON.stringify({same:{decision:'non_urgent',note:'Explicit prior review'},removed:{decision:'urgent'}}):null},setItem(){throw Error('Must not overwrite old storage')}};'''.replace('DATA',json.dumps(data))
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.js';path.write_text(mock+js+'process.stdout.write(JSON.stringify(saved));',encoding='utf-8')
            run=subprocess.run(['node',str(path)],capture_output=True,text=True,check=True)
        saved=json.loads(run.stdout)
        self.assertEqual(saved,{'same':{'decision':'non_urgent','note':'Explicit prior review'}})


if __name__=='__main__':unittest.main()
