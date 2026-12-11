const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/../docs/assets/app.js','utf8');const ctx={localStorage:{getItem:()=>null},Date,Intl,URLSearchParams,Number};vm.createContext(ctx);vm.runInContext(src.slice(0,src.indexOf("document.addEventListener('click'")),ctx);
const bank=JSON.parse(fs.readFileSync(__dirname+'/../data/questions.json','utf8'));
assert.equal(vm.runInContext('questions.length',ctx),203);assert.equal(new Set(bank.map(q=>q.id)).size,203);assert.equal(new Set(bank.map(q=>q.section)).size,13);
for(const q of bank){assert.ok(q.c>=0&&q.c<q.a.length);assert.equal(q.a.some(a=>a.startsWith('+')),false)}
assert.equal(bank[50].a.length,2);
for(const [correct,total,level] of [[70,100,'success'],[69,100,'practice'],[60,100,'practice'],[59,100,'prepare'],[32,45,'success'],[31,45,'practice'],[27,45,'practice'],[26,45,'prepare'],[0,45,'prepare'],[45,45,'success']])assert.equal(ctx.gradeAttempt(correct,total).level,level);
let previous=[];const signatures=new Set();
for(let run=0;run<1000;run++){const items=ctx.selectQuiz(bank,previous);assert.equal(items.length,45);assert.equal(new Set(items.map(q=>q.id)).size,45);const sign=items.map(q=>q.id).sort((a,b)=>a-b).join(',');assert.notEqual(sign,previous.slice().sort((a,b)=>a-b).join(','));signatures.add(sign);for(const q of items){const source=bank.find(x=>x.id===q.id);assert.equal(q.a[q.c],source.a[source.c]);assert.deepEqual([...q.a].sort(),source.a.slice().sort())}previous=items.map(q=>q.id)}
assert.equal(signatures.size,1000);
const fixed=()=>0.5;const one=ctx.selectQuiz(bank,[],fixed);const two=ctx.selectQuiz(bank,one.map(q=>q.id),fixed);assert.notEqual(one.map(q=>q.id).sort().join(','),two.map(q=>q.id).sort().join(','));
console.log('Quiz passed: 203 source records, 13 sections, markers preserved, score boundaries, 1000 unique 45-question attempts, answer remapping, forced-repeat guard.');
