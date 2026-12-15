const $=id=>document.getElementById(id), msg=t=>$('msg').textContent=t;
let doc,focusId,filter='All',picks=new Set(),busy=false;
const current=()=>doc.items.find(x=>x.id===focusId);
function make(tag,txt,cl){const e=document.createElement(tag);e.textContent=txt;if(cl)e.className=cl;return e}
function pill(s){return make('span',s,'pill '+(['Ready','Delivered'].includes(s)?'ok':['Hold','Blocked','Export error'].includes(s)?'hold':''))}
function visible(){return doc.items.filter(x=>(!$('language').value||x.lang===$('language').value)&&(filter==='All'||filter===x.status)&&[x.lang,x.id,x.words].join(' ').toLowerCase().includes($('query').value.toLowerCase()))}
function actions(){
 const x=current(),n=picks.size||1;
 $('approve').textContent='Approve and submit · '+n+' → '+n*3+' files';
 $('approve').disabled=busy||(!picks.size&&!(x.status==='Ready'||(x.status==='Native check'&&$('native').checked)));
 $('count').textContent=picks.size+' selected';
 $('resume').hidden=!['Drive pending','Folder needed','Export error','Exporting'].includes(x.status);
 $('resume').disabled=busy||x.status==='Exporting'&&!x.interrupted;
 $('changes').hidden=!['Ready','Native check','Hold','Blocked'].includes(x.status);
 $('rework').disabled=busy;
}
function redraw(){
 $('stats').replaceChildren();
 for(const s of ['All',...new Set(doc.items.map(x=>x.status))]){
 const b=make('button',s+'  '+doc.items.filter(x=>s==='All'||s===x.status).length,s===filter?'on':'');
 b.onclick=()=>{filter=s;redraw()};$('stats').append(b)}
 const list=$('list');list.replaceChildren();
 for(const x of visible()){
 const row=make('div','','row'+(focusId===x.id?' active':''));
 const box=make('input','');box.type='checkbox';box.checked=picks.has(x.id);box.disabled=x.status!=='Ready';box.setAttribute('aria-label','Select '+x.id);
 box.onchange=()=>{if(box.checked)picks.add(x.id);else picks.delete(x.id);actions()};
 const btn=make('button',''),left=make('span','');left.append(make('strong',x.lang),make('small',x.id+'  ·  '+(x.seconds?x.seconds.toFixed(2)+' s':'No take')));btn.append(left,pill(x.status));btn.onclick=()=>{picks.clear();show(x.id,true)};row.append(box,btn);list.append(row)}
 if(!list.children.length)list.append(make('p','No matches','muted'));actions();
}
function show(id,change=false){
 focusId=id;const x=current();$('title').textContent=x.lang;$('note').textContent=x.reason||x.note;$('serial').textContent=x.id;$('status').replaceChildren(pill(x.status));$('script').textContent=x.words;
 $('confirm').style.display=x.status==='Native check'?'flex':'none';
 $('format').textContent=x.master?'1080 × 1920  ·  '+x.seconds.toFixed(2)+' s  ·  '+x.id:'Waiting for an edited file';
 if(change){$('player').pause();if(x.master)$('player').src='/media/'+x.id;else $('player').removeAttribute('src');$('player').load();$('native').checked=false;$('reason').value='';$('changes').open=false;msg('')}
 $('drive').value=x.destination||localStorage.getItem('astra-folder-'+doc.batch)||'';$('drive').readOnly=!!x.destination;redraw()
}
async function load(){
 const d=await fetch('/batch').then(r=>r.json());const first=!doc;doc=d;
 if(first){$('batch').textContent=d.batch+'  /  '+d.items.length+' originals';for(const k of new Set(d.items.map(x=>x.lang)))$('language').append(new Option(k,k))}
 if(!d.items.some(x=>x.status===filter))filter='All';
 show(focusId||d.items[0].id,first);
}
async function submit(action){
 const xs=action==='approve_and_submit'&&picks.size?doc.items.filter(x=>picks.has(x.id)):[current()];
 const destination=$('drive').value.trim();busy=true;actions();
 try{
 const r=await fetch('/submit',{method:'POST',headers:{'Content-Type':'application/json','X-Astra':doc.token},body:JSON.stringify({items:xs.map(x=>({id:x.id,hash:x.hash,native:x.status==='Native check'&&$('native').checked})),action,destination,note:$('reason').value})});
 const res=await r.json();if(!r.ok)throw Error(res.error);
 if(destination)localStorage.setItem('astra-folder-'+doc.batch,destination);
 picks.clear();$('native').checked=false;await load();msg(res.queued?'Submitted '+res.queued+' for export. Keep the dashboard server running.':'Correction saved for rework.')
 }catch(e){msg(e.message)}finally{busy=false;actions()}
}
$('native').onchange=actions;$('language').onchange=redraw;$('query').oninput=redraw;
$('approve').onclick=()=>submit('approve_and_submit');$('rework').onclick=()=>submit('rework');$('resume').onclick=()=>submit('resume');
$('all').onclick=()=>{picks=new Set(visible().filter(x=>x.status==='Ready').map(x=>x.id));redraw()};$('clear').onclick=()=>{picks.clear();redraw()};
load().catch(e=>msg(e.message));setInterval(()=>{if(!busy&&doc?.items.some(x=>x.status==='Exporting'))load().catch(()=>msg('Dashboard offline. Reopen the launcher.'))},4000)
