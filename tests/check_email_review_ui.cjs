// Exercise page logic on invented fixtures without displaying real message bodies.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
let script=html.split('<script>')[1].split('</script>')[0];
const marker=script.indexOf(';const sourceHash=');assert(marker>0);
script='const rows='+JSON.stringify([{id:'fixture1',subject:'Example',text:'A fictional message.',source_name:'Fixture'},
 {id:'fixture2',subject:'Second',text:'Another fictional message.',source_name:'Fixture'}])+script.slice(marker);
const memory={};let elements,downloads,blob;
function start(){
 elements={};downloads=[];blob=null;
 const get=id=>elements[id]??=({value:'',checked:false,textContent:'',disabled:false});
 const context={document:{getElementById:get,createElement:()=>({click(){downloads.push(this.download)}})},
  localStorage:{getItem:k=>memory[k],setItem:(k,v)=>memory[k]=v},
  Blob:class {constructor(parts,options){this.parts=parts;this.options=options;blob=this}},
  URL:{createObjectURL:()=> 'blob:fixture',revokeObjectURL:()=>{}},console};
 vm.runInNewContext(script,context);return get;
}
let el=start();assert.equal(el('prev').disabled,true);
el('export').onclick();assert.equal(downloads.length,0);
el('reviewer').value='Fixture reviewer';el('decision').value='non_urgent';el('note').value='No required action';
el('export').onclick();assert.equal(downloads.length,0);assert.match(el('message').textContent,/privacy/);
el('privacy').checked=true;el('export').onclick();assert.equal(downloads.length,1);
assert.equal(blob.parts.join('').charCodeAt(0),0xfeff);
assert(blob.parts.join('').includes(String.fromCharCode(13,10)));
assert(!blob.parts.join('').includes(String.fromCharCode(92)+'r'));
assert(blob.parts.join('').includes('dot_email_v1'));
assert(blob.parts.join('').includes('receipt_evidence'));
const priorDownloads=downloads.length;
el('receipt').value='2026-12-30T12:00:00';
el('export').onclick();assert.equal(downloads.length,priorDownloads);
el('receipt').value='2026-12-30T12:00:00+02:00';
el('export').onclick();assert.equal(downloads.length,priorDownloads);
el('receiptEvidence').value='Checked received metadata in fixture';
el('export').onclick();assert.equal(downloads.length,priorDownloads+1);
assert(blob.parts.join('').includes('2026-12-30T12:00:00+02:00'));
assert(blob.parts.join('').includes('Checked received metadata in fixture'));
el('next').onclick();assert(el('status').textContent.startsWith('2 / 2'));
el('prev').onclick();assert.equal(el('decision').value,'non_urgent');
el=start();assert.equal(el('decision').value,'non_urgent');assert.equal(el('reviewer').value,'Fixture reviewer');
el('body').value='=SUM(A1)';el('export').onclick();assert(blob.parts.join('').includes("'=SUM(A1)"));
console.log('PASS: export, privacy, receipt timezone/evidence guards, CSV escaping, navigation and autosave');
