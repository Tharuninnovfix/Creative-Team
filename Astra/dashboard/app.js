'use strict';
const $=id=>document.getElementById(id);
const el=(tag,t='',style='')=>{const e=document.createElement(tag);e.textContent=t;e.className=style;return e};
let state,language='',saving=0,queue=Promise.resolve(),stale=false;
const videos=new Map(),cards=new Map();
function notice(t,bad=false){$('message').textContent=t;$('message').className=bad?'bad':''}
function count(){
 const approved=state.items.filter(x=>x.decision==='approve').length;
 const rejected=state.items.filter(x=>x.decision==='reject').length;
 return {approved,rejected,pending:state.items.length-approved-rejected}
}
function refresh(){
 let n=count();
 $('stats').replaceChildren(el('span',n.approved+' approved','yes'),el('span',n.rejected+' rejected','no'),el('span',n.pending+' pending','wait'));
 $('finish').disabled=!!(saving||n.pending||stale||!state.items.length);
 $('finish').textContent=n.pending?n.pending+' left to review':n.approved?'Continue to Drive':'Finish review';
 let visible=0;
 for(const x of state.items){
  const c=cards.get(x.id);
  c.hidden=!!((language&&x.lang!==language)||($('filter').value&&x.decision!==$('filter').value));
  if(c.hidden)videos.get(x.id)?.pause();else visible++;
  c.dataset.choice=x.decision;
  c.querySelector('.badge').textContent={approve:'Approved',reject:'Rejected',pending:'Pending'}[x.decision];
  for(const b of c.querySelectorAll('[data-vote]')){
   b.setAttribute('aria-pressed',b.dataset.vote===x.decision?'true':'false');
   b.disabled=stale||x.locked;
  }
 }
 $('none').hidden=!!visible;
}
async function post(payload){
 const r=await fetch('/board',{method:'POST',headers:{'Content-Type':'application/json','X-Astra':state.token},body:JSON.stringify({...payload,revision:state.revision})});
 if(r.status===403)throw Error('Refresh the page to reconnect.');
 const d=await r.json();
 if(!r.ok)throw Error(d.error||'Could not save.');
 state.revision=d.revision;
 return d;
}
function vote(x,decision){
 if(stale)return;
 if(x.decision===decision||x.locked)return;
 const native=x.native&&decision==='approve';
 if(native&&!window.confirm('Fluent listener for '+x.id+': have you heard this exact edit and confirmed the words and pronunciation?'))return;
 x.decision=decision;
 saving++;refresh();notice('Saving…');
 queue=queue.then(async()=>{
  try{
   if(stale)return;
   await post({action:'vote',id:x.id,hash:x.hash,decision,native});
   if(saving===1)notice('Saved on this device');
  }catch(e){stale=true;notice(e.message,true)}
  finally{saving--;refresh()}
 });
}
function play(x,screen){
 for(const v of videos.values())v.pause();
 let v=videos.get(x.id);
 if(!v){
  v=document.createElement('video');v.src='/media/'+encodeURIComponent(x.id);v.playsInline=true;v.controls=true;
  v.setAttribute('aria-label',x.id+' '+x.lang);
  v.onplay=()=>{for(const other of videos.values())if(other!==v)other.pause()};
  videos.set(x.id,v);screen.replaceChildren(v);screen.style.aspectRatio="9/16"
 }
 v.play().catch(e=>{if(e.name!=='AbortError')notice('Check the video and Git LFS for '+x.id,true)});
}
function card(x){
 const c=el('article','','card'),screen=el('div','','screen');
 const img=new Image();img.alt='';img.loading='lazy';img.src='/poster/'+encodeURIComponent(x.id);
 const open=el('button','','play');open.setAttribute('aria-label','Play '+x.id+' '+x.lang);open.append(el('span','▶'));open.onclick=()=>play(x,screen);
 screen.append(img,open);
 const box=el('div','','info'),line=el('div','','line');
 line.append(el('strong',x.lang),el('small',x.id+' · '+Number(x.seconds).toFixed(1)+'s'));
 const actions=el('div','','decision');
 for(const [a,t] of [['approve','Approve'],['reject','Reject']]){
  const b=el('button',t,a);b.dataset.vote=a;b.onclick=()=>vote(x,a);actions.append(b)
 }
 box.append(line,actions);
 if(x.hint){const tip=el('div',x.hint,'hint');box.append(tip)}
 const badge=el('span','','badge');c.append(screen,badge,box);cards.set(x.id,c);return c
}

$('finish').onclick=()=>{
 const n=count();if(n.pending||saving||stale)return;
 for(const v of videos.values())v.pause();
 $('heading').textContent=n.approved?(state.archive?'Request private delivery':'Send approved videos'):'Finish review';
 $('summary').textContent=n.approved+' approved · '+n.rejected+' rejected';
 $('folder').hidden=$('folder').previousElementSibling.hidden=!n.approved;
 $('folder').required=!!n.approved;
 $('submit').textContent=!n.approved?'Finish review':state.archive?'Queue request':'Approve and submit';
 $('route').textContent=!n.approved?'No files will be sent.':state.archive?'The original private delivery is recorded in History. A new request goes to the connected workspace for review. QC holds stay in place.':'Choose a parent folder. Cleared videos go into language folders with 9×16, 1×1 and 16×9 versions. Held edits stay here. Drive requires a connected account.';
 $('warning').textContent='';$('dialog').showModal()
};
$('cancel').onclick=()=>$('dialog').close();
$('send').onsubmit=async e=>{
 e.preventDefault();$('submit').disabled=true;
 try{
  const r=await post({action:'submit',destination:count().approved?$('folder').value.trim():'',items:state.items.map(x=>({id:x.id,hash:x.hash,decision:x.decision}))});
  $('dialog').close();notice(r.message);
 }catch(err){$('warning').textContent=err.message}
 finally{$('submit').disabled=false}
};
$('filter').onchange=refresh;
async function start(){
 const res=await fetch('/board',{cache:'no-store'});if(!res.ok)throw Error('Could not load this collection.');
 state=await res.json();
 $('subtitle').textContent=state.items.length+' videos · '+new Set(state.items.map(x=>x.lang)).size+' languages · '+(state.archive?'Your approved collection':'Current batch');
 const langs=[...new Set(state.items.map(x=>x.lang))].sort();
 for(const lang of ['',...langs]){
  const btn=el('button',lang||'All',lang?'':'on');
  btn.append(el('span',state.items.filter(x=>!lang||x.lang===lang).length));
  btn.onclick=()=>{language=lang;for(const b of $('languages').children)b.classList.toggle('on',b===btn);refresh()};
  $('languages').append(btn)
 }
 for(const item of state.items)$('grid').append(card(item));
 const none=el('p','No videos match this filter.','muted');none.id='none';$('grid').append(none);
 refresh();notice(state.message||'Saved on this device');
}
start().catch(e=>notice(e.message,true));

function table(title,cols,rows){
 const panel=el('div','','panel'),t=el('table'),hd=el('thead'),tr=el('tr'),bd=el('tbody');
 for(const label of cols)tr.append(el('th',label));
 hd.append(tr);t.append(hd,bd);
 for(const row of rows){const line=el('tr');for(const cell of row)line.append(el('td',String(cell)));bd.append(line)}
 panel.append(el('h2',title),t);return panel
}
async function historyView(){
 const report=$('reports');
 await queue;
 const data=await (await fetch('/history',{cache:'no-store'})).json();
 const rows=data.catalog;
 const tally=(items)=>[items.length,...['approve','reject','pending'].map(a=>items.filter(x=>x.action===a).length),items.filter(x=>x.uploads===3).length];
 const total=el('div','','totals'),counts=tally(rows);
 for(const [title,num] of [['Videos generated',counts[0]],['Approved',counts[1]],['All three ratios delivered',counts[4]],['Drive files verified',rows.reduce((s,x)=>s+x.uploads,0)]]){
  const m=el('div',title,'metric');m.append(el('strong',String(num)));total.append(m)
 }
 const lang=[...new Set(rows.map(x=>x.lang))].sort().map(k=>[k,...tally(rows.filter(x=>x.lang===k))]);
 const byDate=new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',year:'numeric'});
 const days=[...new Set(rows.map(x=>x.date))].sort().reverse().map(k=>[byDate.format(new Date(k+'T12:00:00')),...tally(rows.filter(x=>x.date===k))]);
 const columns=['Generated','Approved','Rejected','Pending','Delivered'];
 report.replaceChildren(total,table('Languages',['Language',...columns],lang),table('Activity by day',['Date',...columns],days),table('Video history',['Video','Batch','Language','Decision','Drive files'],[...rows].reverse().map(x=>[x.ref,x.batch,x.lang,{approve:'Approved',reject:'Rejected',pending:'Pending'}[x.action],x.uploads+' / 3'])))
}
function switchView(hist){
 for(const v of videos.values())v.pause();
 $('today').hidden=hist;$('history').hidden=!hist;
 $('now').classList.toggle('selected',!hist);$('past').classList.toggle('selected',hist);
 if(hist)historyView().catch(e=>notice(e.message,true));
 window.scrollTo(0,0)
}
$('now').onclick=()=>switchView(false);
$('past').onclick=()=>switchView(true);
