'use strict';
const root = document.querySelector('#content');
const KEY = 'python-workshop-day03-v1';
let catalog;
let theme='dark', toastTimer;
const THEME_STORAGE='python-workshop-day02-v1';
try {const stored=JSON.parse(localStorage.getItem(THEME_STORAGE));if(['dark','light'].includes(stored?.theme))theme=stored.theme;} catch { /* Default theme when storage is unavailable. */ }
function applyTheme() {document.documentElement.dataset.theme=theme;document.querySelector('#theme-toggle').textContent=theme==='dark'?'Light theme':'Dark theme';}
document.querySelector('#theme-toggle').addEventListener('click',()=>{theme=theme==='dark'?'light':'dark';applyTheme();try{const stored=JSON.parse(localStorage.getItem(THEME_STORAGE))||{};localStorage.setItem(THEME_STORAGE,JSON.stringify({...stored,version:1,progress:stored.progress||{},theme}));}catch{/* Keep the selected theme for this session. */}});
applyTheme();
let progress = {runs:[], independent:[], scores:[]};
try { const stored=JSON.parse(localStorage.getItem(KEY)); if(stored && ['runs','independent','scores'].every(k=>Array.isArray(stored[k]))) progress=stored; } catch { /* Corrupt or unavailable storage must not prevent lessons. */ }
function save() { try {localStorage.setItem(KEY,JSON.stringify(progress));} catch { /* Session remains usable. */ } }
function el(tag,text,parent=root) {const node=document.createElement(tag);if(text!==undefined)node.textContent=text; if(parent)parent.append(node); return node;}
function json(value) {return JSON.stringify(value,null,2);}
function button(text,action,parent=root) {const b=el('button',text,parent); b.type='button';b.addEventListener('click',action);return b;}
function pre(value,parent=root) {const code=el('pre',typeof value==='string'?value:json(value),parent);code.className='code output';return code;}
function toast(message) {clearTimeout(toastTimer);const node=document.querySelector('#toast');node.textContent=message;node.style.display='block';toastTimer=setTimeout(()=>{node.style.display='none';},3500);}
function panel(parent=root) {const node=el('section',undefined,parent);node.className='panel';return node;}
function pageHeading(eyebrow,title,description,badge='LOCAL WORKBENCH') {const node=el('div');node.className='page-heading';const text=el('div',undefined,node);el('div',eyebrow,text).className='eyebrow';el('h1',title,text);el('p',description,text);el('span',badge,node).className='badge success';}
async function request(path,options={}) {const start=performance.now();const response=await fetch(path,options); const data=await response.json();return {status:response.status,latency_ms:Math.round((performance.now()-start)*100)/100,data};}
function post(path,data) {return request(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});}
function markRun(id) {if(!progress.runs.includes(id))progress.runs.push(id);save();}
function overview() {
 const heading=el('header');heading.className='page-heading';
 const introduction=el('div',undefined,heading);
 el('p','YOUR NEXT STEP / DAY 03',introduction).className='eyebrow';
 el('h1','Build fluency. One function at a time.',introduction);
 el('p','Explore Python functions and advanced concepts, inspect real execution, then apply what you learn to the Industrial Asset Intelligence API.',introduction);
 el('span','LOCAL WORKBENCH',heading).className='badge success';
 const explored=catalog.topics.filter(t=>progress.runs.includes(t.id)).length;
 const references=catalog.challenges.filter(c=>progress.runs.includes(c.id)).length;
 const independent=catalog.challenges.filter(c=>progress.independent.includes(c.id)).length;
 const latest=progress.scores.at(-1);
 const metrics=el('div');metrics.className='metrics';
 [
  ['Topics',String(catalog.topics.length),`${explored} explored so far`],
  ['Reference challenges',`${references} / ${catalog.challenges.length}`,'Allowlisted reference runs'],
  ['Independent practice',`${independent} / ${catalog.challenges.length}`,'Self-reported, never inferred'],
  ['Knowledge check',latest===undefined?'Not taken':`${latest}%`,'30 questions · 9 learning topics']
 ].forEach(([label,value,note])=>{const card=el('article',undefined,metrics);card.className='metric';el('span',label,card).className='label';el('strong',value,card).className='value';el('small',note,card);});
 const section=el('div');section.className='section-title';el('h2','Your learning workbench',section);el('span','10 TOPICS',section).className='badge';
 const grid=el('div');grid.className='topic-grid';
 catalog.topics.forEach((topic,index)=>{
  const card=el('a',undefined,grid);card.className='topic-card';card.href='#'+topic.id;
  el('span',String(index+1).padStart(2,'0'),card).className='topic-number';
  const body=el('div',undefined,card);el('h3',topic.title,body);el('p',topic.enterprise,body);
  const done=progress.runs.includes(topic.id);el('small',`${done?1:0} / 1 references explored`,body);
  const track=el('div',undefined,body);track.className='progress-track';el('span',undefined,track).style.width=done?'100%':'0%';
  el('span','↗',card).className='muted';
 });
 el('p','Reference execution shows how Python works; it does not prove independent completion. Practice is a separate self-report. Knowledge checks are graded by the backend.',root).className='notice';
 const panel=el('section');panel.className='panel';el('h2','Revision & readiness',panel);
 el('p',latest>=80&&independent===catalog.challenges.length?'Ready for a mentor review':'Practice in progress',panel);
 el('p',latest===undefined?'Take the knowledge check to guide revision. Start with argument binding, mutable defaults, closure state and decorator order.':latest<80?'Review the explanations in the knowledge check, revisit the topic workbenches, then retry for the 80% target.':'Your latest knowledge check meets the 80% target. Re-solve the coding challenges unaided and explain the edge cases.',panel).className='muted';
 el('p','Verified independent coding mastery: unassessed.',panel).className='muted';
 const links=el('div',undefined,panel);links.className='toolbar day03-links';
 [['Coding challenges','#challenges'],['Knowledge check','#assessment'],['Asset dashboard','#dashboard'],['Learning progress','#progress']].forEach(([label,href])=>{const a=el('a',label,links);a.href=href;a.className='badge';});
 const actions=el('div',undefined,panel);actions.className='toolbar';
 button('Export progress JSON',()=>{const url=URL.createObjectURL(new Blob([json({version:1,exported_at:new Date().toISOString(),progress})],{type:'application/json'}));const a=el('a',undefined,null);a.href=url;a.download='day03-learning-progress.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);},actions);
 button('Reset learning progress',()=>{if(confirm('Reset Day 3 reference runs, self-reported practice and assessment scores?')){progress={runs:[],independent:[],scores:[]};save();render();}},actions);
}
function workbench(spec,parent=root) {
 const card=el('section',undefined,parent);card.className='card';
 const split=el('div',undefined,card);split.className='split';
 const left=el('div',undefined,split);const inputPanel=panel(left);
 el('h2','01 / Input',inputPanel);el('p',spec.explanation||spec.prompt,inputPanel).className='muted';
 const controls=el('div',undefined,inputPanel);controls.className='controls';
 const label=el('label','Editable JSON inputs',controls);label.className='wide';
 const input=el('textarea',json(spec.sample),label);input.setAttribute('aria-label',spec.title+' inputs');input.spellcheck=false;input.rows=5;
 const expected=panel(left);el('div','FIXTURE EXPECTATION · ONLY FOR UNEDITED INPUT',expected).className='panel-label';pre(spec.expected,expected);
 const actions=el('div',undefined,inputPanel);actions.className='toolbar';
 const status=el('div','Ready. Custom inputs may have no predefined expected result.',inputPanel);status.className='status';status.setAttribute('role','status');
 const outputPanel=panel(split);el('h2','02 / Output & execution',outputPanel);
 const output=el('div','Your output appears here. Every run executes Python on the backend.',outputPanel);output.className='empty execution-result';
 const run=button('Run Python',async()=>{run.disabled=true;status.className='status';status.textContent='Running Python…';try{const result=await post('/api/day-03/execute',{operation:spec.id,data:JSON.parse(input.value)});status.textContent=`HTTP ${result.status} · ${result.latency_ms} ms round trip`;status.className=result.status===200?'status success':'status error';output.className='code output execution-result';output.textContent=json(result.data);if(result.status===200)markRun(spec.id);}catch(error){status.className='status error';status.textContent='Unable to run: '+error.message;}finally{run.disabled=false;}},actions);run.className='primary';
 button('Reset',()=>{input.value=json(spec.sample);status.className='status';status.textContent='Reset to sample inputs.';output.className='empty execution-result';output.textContent='Inputs reset. Run Python to see a new result.';},actions);
 const codePanel=panel(left);const codeHeader=el('div',undefined,codePanel);codeHeader.className='panel-header';el('h2','Python reference',codeHeader);
 button('Copy code',async()=>{try{await navigator.clipboard.writeText(spec.code);status.textContent='Code copied.';toast('Copied to clipboard.');}catch{status.textContent='Clipboard unavailable. Select the reference code below to copy.';toast(status.textContent);}},codeHeader);
 if(spec.tests){const reference=el('details',undefined,codePanel);el('summary','Reveal solution — attempt independently first',reference);pre(spec.code,reference);}else pre(spec.code,codePanel);
 const context=panel(card);el('h2','Execution explanation',context);el('p',spec.explanation||spec.prompt,context).className='muted';
 if(spec.typescript){el('h3','TypeScript comparison',context);pre(spec.typescript,context);el('h3','Enterprise use',context);el('p',spec.enterprise,context).className='muted';}
 if(spec.tests){const fixtures=el('details',undefined,context);fixtures.className='reference-tests';el('summary','Explicit test cases',fixtures);pre(spec.tests,fixtures);
 button('Run reference test cases',async()=>{status.textContent='Checking fixtures…';try{const results=[];for(const test of spec.tests){const r=await post('/api/day-03/execute',{operation:spec.id,data:test.input});results.push({input:test.input,http:r.status,expected:test.expected,actual:r.data.output,passed:r.status===200&&r.data.matches===true});}output.className='code output execution-result';output.textContent=json(results);const passed=results.every(r=>r.passed);status.className=passed?'status success':'status error';status.textContent=passed?'All reference fixtures passed. Independent mastery remains unverified.':'Some reference fixtures failed.';}catch(error){status.className='status error';status.textContent=error.message;}},context);
 const row=el('div',undefined,inputPanel);row.className='check-row';const check=el('input',undefined,row);check.type='checkbox';check.id='independent-'+spec.id;check.checked=progress.independent.includes(spec.id);const checkLabel=el('label','I independently implemented and tested this challenge (self-report, not verified).',row);checkLabel.htmlFor=check.id;check.addEventListener('change',()=>{progress.independent=progress.independent.filter(id=>id!==spec.id);if(check.checked)progress.independent.push(spec.id);save();toast('Independent practice self-report updated.');});}
}
function challenges() {
 pageHeading('APPLY YOUR KNOWLEDGE','15 independent coding challenges','Implement locally before opening the reference. Checkboxes record your claim, not verified mastery.','EXECUTES REAL PYTHON');
 const selection=panel();const label=el('label','Choose a coding challenge',selection);const select=el('select',undefined,label);select.setAttribute('aria-label','Challenge');
 catalog.challenges.forEach((spec,index)=>{const option=el('option',`${String(index+1).padStart(2,'0')} · ${spec.title}`,select);option.value=spec.id;});
 const host=el('div');const draw=()=>{host.replaceChildren();workbench(catalog.challenges.find(spec=>spec.id===select.value),host);};select.addEventListener('change',draw);draw();
}
function assessment() {
 pageHeading('VERIFY YOUR UNDERSTANDING','Knowledge check · 80% passing target','30 single-select questions across nine topics. Unanswered questions count as incorrect. Scores do not verify independent coding mastery.');
 const form=el('form',undefined,panel());
 catalog.questions.forEach(q=>{const group=el('fieldset',undefined,form);group.className='question day03-question';el('legend',`${q.id+1}. ${q.prompt}`,group);q.options.forEach((option,index)=>{const label=el('label',undefined,group);const radio=el('input',undefined,label);radio.type='radio';radio.name='q'+q.id;radio.value=index;label.append(document.createTextNode(option));});});
 const grade=el('button','Grade assessment',form);grade.type='submit';grade.className='primary';const output=el('section');output.setAttribute('role','status');
 form.addEventListener('submit',async event=>{event.preventDefault();grade.disabled=true;output.replaceChildren();try{const answers=catalog.questions.map(q=>{const chosen=form.querySelector(`input[name="q${q.id}"]:checked`);return chosen?Number(chosen.value):null;});const result=await post('/api/day-03/assessment',{answers});if(result.status!==200)throw new Error(json(result.data));el('h2',`${result.data.correct}/30 · ${result.data.percent}% · ${result.data.passed?'Passed':'Retry recommended'}`,output);el('p',result.data.mastery,output);pre(result.data.topics,output);result.data.results.forEach((r,i)=>el('p',`${i+1}. ${r.correct?'Correct':'Incorrect'} — ${r.explanation} Correct answer: ${catalog.questions[i].options[r.answer]}`,output));progress.scores.push(result.data.percent);progress.scores=progress.scores.slice(-20);save();output.scrollIntoView({behavior:'smooth'});}catch(error){el('p',error.message,output);}finally{grade.disabled=false;}});
 button('Retry assessment',()=>{form.reset();output.replaceChildren();form.scrollIntoView();});
}
function renderData(data,parent) {
 const report=data.result||data;
 const numeric=Object.entries(report).filter(([k,v])=>typeof v==='number' && k!=='id');
 if(numeric.length){const grid=el('div',undefined,parent);grid.className='metrics';numeric.forEach(([k,v])=>{const card=el('article',undefined,grid);card.className='metric';el('span',k.replaceAll('_',' '),card).className='label';el('strong',Number.isInteger(v)?String(v):v.toFixed(2),card).className='value';});}
 const rows=data.items||(data.id?[data]:[]);
 if(rows.length){const wrap=el('div',undefined,parent);wrap.className='table-wrap';const table=el('table',undefined,wrap);const head=el('tr',undefined,el('thead',undefined,table));const keys=['id','name','temperature','pressure','classification'];keys.forEach(k=>el('th',k,head));const body=el('tbody',undefined,table);rows.forEach(row=>{const tr=el('tr',undefined,body);keys.forEach(k=>el('td',String(row[k]),tr));});}
 else if(data.items)el('p','No assets match these filters.',parent);
}
function dashboard() {
 pageHeading('INDUSTRIAL ASSET INTELLIGENCE','Asset dashboard','Explore real API responses. HTTP status and browser latency are measured; report duration measures the Python service.','LIVE API DATA');
 const form=panel();form.classList.add('controls');
 function field(title,value,type='text'){const label=el('label',title,form);const input=el('input',undefined,label);input.value=value;input.type=type;return input;}
 const search=field('Name filter','');const threshold=field('Critical temperature threshold',80,'number');const offset=field('Offset',0,'number');const limit=field('Page size',10,'number');
 const activeLabel=el('label','Activity',form);const active=el('select',undefined,activeLabel);[['','All'],['true','Active'],['false','Inactive']].forEach(([v,t])=>{const o=el('option',t,active);o.value=v;});
 const sortLabel=el('label','Sort',form);const sort=el('select',undefined,sortLabel);['id','name','temperature','pressure'].forEach(v=>el('option',v,sort));const descLabel=el('label','Descending',form);const desc=el('input',undefined,descLabel);desc.type='checkbox';
 const status=el('p','Ready');status.setAttribute('role','status');const visual=el('section');visual.setAttribute('aria-label','Asset results');const output=pre({});
 async function show(path,options){visual.replaceChildren();status.textContent='Loading…';try{const r=await request(path,options);status.textContent=`HTTP ${r.status} · ${r.latency_ms} ms round trip`;output.textContent=json(r.data);if(r.status===200)renderData(r.data,visual);}catch(error){status.textContent='Request failed: '+error.message;}}
 button('Load assets',()=>{const params=new URLSearchParams({search:search.value,threshold:threshold.value,offset:offset.value,limit:limit.value,sort:sort.value,descending:desc.checked});if(active.value)params.set('active',active.value);show('/api/day-03/assets?'+params);},form);
 button('Generate report',()=>show('/api/day-03/report?'+new URLSearchParams({threshold:threshold.value})),form);
 const assetId=field('Asset ID',101,'number');button('Get asset',()=>show('/api/day-03/assets/'+encodeURIComponent(assetId.value)),form);
 const sensors=field('Sensor readings (JSON array)','[40,50,90]');button('Calculate sensor metrics',()=>{try{show('/api/day-03/sensor-metrics',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({readings:JSON.parse(sensors.value)})});}catch(error){status.textContent=error.message;}},form);
 const actual=field('Actual output',850,'number');const expected=field('Expected output',1000,'number');button('Calculate efficiency',()=>show('/api/day-03/efficiency?'+new URLSearchParams({actual_output:actual.value,expected_output:expected.value})),form);
}
function render() {
 if(!catalog)return;root.replaceChildren();const id=location.hash.slice(1)||'overview';
 if(id==='overview')overview();
 else if(id==='assessment')assessment();
 else if(id==='dashboard')dashboard();
 else if(id==='challenges')challenges();
 else if(id==='progress'){pageHeading('YOUR LEARNING JOURNEY','Learning progress','Reference runs, independent practice and knowledge checks stay separate.');el('p',`${progress.runs.length}/15 references run · ${progress.independent.length}/15 independent completions self-reported`);el('p','Verified independent coding mastery: unassessed. Review your own source and tests with a mentor.');pre({knowledgeCheckScores:progress.scores});el('p','Stored only in this browser; editable and not a certification.');button('Clear Day 3 progress',()=>{progress={runs:[],independent:[],scores:[]};save();render();});}
 else {const topic=catalog.topics.find(t=>t.id===id)||catalog.topics[0];pageHeading('TOPIC '+String(catalog.topics.indexOf(topic)+1).padStart(2,'0')+' / EXPERIMENT',topic.title,topic.enterprise,'EXECUTES REAL PYTHON');workbench(topic);}
 document.querySelectorAll('nav a').forEach(a=>{const current=a.hash==='#'+id;a.classList.toggle('active',current);if(current)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
 root.focus({preventScroll:true});window.scrollTo(0,0);
}
window.addEventListener('hashchange',render);
(async()=>{try{const result=await request('/api/day-03/catalog');if(result.status!==200)throw new Error('HTTP '+result.status);catalog=result.data;const nav=document.querySelector('#navigation');catalog.topics.forEach((t,i)=>{const a=el('a',undefined,nav);el('span',String(i+1).padStart(2,'0'),a);a.append(document.createTextNode(t.title));a.href='#'+t.id;});render();}catch(error){root.replaceChildren();el('h1','Unable to load lessons');el('p',error.message);button('Retry loading',()=>location.reload());}})();
