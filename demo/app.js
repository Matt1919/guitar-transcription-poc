'use strict';
const $=id=>document.getElementById(id);
let data, notes, activeId, changed=false;
const players=['mixture','guitar','residual'].map($);
players.forEach(a=>a.addEventListener('play',()=>players.forEach(b=>{if(a!==b)b.pause();})));
const names={tes01_vocal:['Guitar + vocals','Extraction & note review'],tes03_weak:['Weak guitar','Known miss · restore notes'],tes01_absent_vocal:['No guitar','False-note filtering']};
for(const [id,[name,sub]] of Object.entries(names)){
 const b=document.createElement('button');b.dataset.id=id;const strong=document.createElement('strong');strong.textContent=name;const small=document.createElement('small');small.textContent=sub;b.append(strong,small);
 b.onclick=()=>{if(id===activeId)return;if(changed&&!confirm('Discard unsaved note edits and switch sample?'))return;load(id);};$('samples').append(b);
}
function load(id){
 activeId=id;data=SESSIONS[id];notes=data.notes.map(n=>({...n,keep:!n.suggested_remove}));changed=false;players.forEach(a=>{a.pause();a.src='samples/'+id+'/'+a.id+'.wav';});
 document.querySelectorAll('nav button').forEach(b=>{b.classList.toggle('selected',b.dataset.id===id);b.setAttribute('aria-pressed',b.dataset.id===id);});
 $('title').textContent=names[id][0];$('case-tag').textContent=id.toUpperCase();$('duration').textContent=data.duration.toFixed(0)+' s';$('raw-count').textContent=notes.length;$('margin').textContent=data.windows[0].clap_margin.toFixed(3);
 const weak=id==='tes03_weak', absent=id==='tes01_absent_vocal';$('status').classList.toggle('warn',weak);
 $('status').textContent=weak?'Known failure: the filter removes a real, quiet guitar. Use “Restore all” to recover its 73 raw notes and review them.':absent?'No guitar is present in this controlled mixture. The filter removes all 14 raw note candidates; the original events remain recoverable.':'Guitar retained by the filter. All 51 raw notes are available for review; pitch and timing can still contain transcription errors.';
 $('error').textContent='';render();
}
function draw(){
 $('kept-count').textContent=notes.filter(n=>n.keep).length;
 const c=$('roll'),ctx=c.getContext('2d'),W=c.width,H=c.height,left=48,right=18,top=12,bottom=27;
 ctx.clearRect(0,0,W,H);const pitches=notes.map(n=>Number(n.pitch)).filter(Number.isFinite),lo=Math.max(0,Math.min(40,...pitches)-2),hi=Math.min(127,Math.max(76,...pitches)+2),x=t=>left+t/data.duration*(W-left-right),y=p=>top+(hi-p)/(hi-lo)*(H-top-bottom);
 ctx.font='12px Segoe UI';ctx.textAlign='right';ctx.fillStyle='#8b9b80';ctx.lineWidth=1;
 for(let p=Math.ceil(lo/12)*12;p<=hi;p+=12){ctx.fillText('C'+(p/12-1),left-10,y(p)+4);ctx.strokeStyle='#e3eadb';ctx.beginPath();ctx.moveTo(left,y(p));ctx.lineTo(W-right,y(p));ctx.stroke();}
 ctx.textAlign='center';for(let t=0;t<=data.duration;t+=1){ctx.strokeStyle='#e9eee2';ctx.beginPath();ctx.moveTo(x(t),top);ctx.lineTo(x(t),H-bottom);ctx.stroke();ctx.fillStyle='#88987c';ctx.fillText(t+'s',x(t),H-7);}
 for(const n of notes){if(![n.start,n.end,n.pitch].every(v=>Number.isFinite(Number(v))))continue;ctx.fillStyle=n.keep?'#74965a':'#cbd2c5';ctx.fillRect(x(n.start),y(n.pitch)-3,Math.max(3,x(n.end)-x(n.start)),6);}
 const t=$('guitar').currentTime;if(t>0){ctx.strokeStyle='#bf8a4e';ctx.beginPath();ctx.moveTo(x(t),top);ctx.lineTo(x(t),H-bottom);ctx.stroke();}
}
function render(){
 $('notes').replaceChildren();notes.forEach((n,i)=>{const tr=document.createElement('tr');if(n.suggested_remove)tr.className='suspect';const td=document.createElement('td'),keep=document.createElement('input');keep.type='checkbox';keep.checked=n.keep;keep.setAttribute('aria-label','Keep note '+(i+1));keep.onchange=()=>{n.keep=keep.checked;changed=true;draw();};td.append(keep);tr.append(td);
 for(const k of ['pitch','start','end','velocity']){const td=document.createElement('td'),input=document.createElement('input');input.type='number';input.step=['start','end'].includes(k)?'.001':'1';input.value=['start','end'].includes(k)?Number(n[k]).toFixed(3):n[k];input.setAttribute('aria-label',k+' note '+(i+1));input.onchange=()=>{n[k]=input.value===''?NaN:Number(input.value);changed=true;draw();};td.append(input);tr.append(td);}
 const hint=document.createElement('td');hint.textContent=n.suggested_remove?'Check / recover':'—';tr.append(hint);$('notes').append(tr);});draw();
}
function download(blob,name){const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function exportNotes(kind){try{$('error').textContent='';const ns=validateNotes(notes,data.duration);if(kind==='json')download(new Blob([JSON.stringify({sample:activeId,duration:data.duration,notes:ns},null,2)],{type:'application/json'}),activeId+'-corrected.json');else download(new Blob([midiBytes(ns)],{type:'audio/midi'}),activeId+'-corrected.mid');}catch(e){$('error').textContent='Invalid note: use 0 ≤ start < end ≤ 10 s, integer pitch 0–127 and velocity 1–127.';}}
 $('all').onclick=()=>{notes.forEach(n=>n.keep=true);changed=true;render();};$('suggest').onclick=()=>{notes.forEach(n=>n.keep=!n.suggested_remove);changed=true;render();};$('add').onclick=()=>{const start=Math.min($('guitar').currentTime,data.duration-.1);notes.push({start,end:Math.min(start+.25,data.duration),pitch:60,velocity:90,keep:true});changed=true;$('note-editor').open=true;render();};$('json').onclick=()=>exportNotes('json');$('midi').onclick=()=>exportNotes('midi');$('guitar').addEventListener('timeupdate',draw);
 $('roll').onclick=e=>{const r=$('roll').getBoundingClientRect(),xx=(e.clientX-r.left)/r.width*1400;$('guitar').currentTime=Math.max(0,Math.min(data.duration,(xx-48)/(1400-66)*data.duration));draw();};
 window.addEventListener('beforeunload',e=>{if(changed){e.preventDefault();e.returnValue='';}});load('tes01_vocal');
