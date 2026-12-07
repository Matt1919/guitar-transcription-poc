/* Offline editor and standard MIDI encoder; no network or server. */
function validateNotes(notes, duration) {
  return notes.filter(n => n.keep !== false).map(n => {
    const r = {start:Number(n.start), end:Number(n.end), pitch:Number(n.pitch), velocity:Number(n.velocity)};
    if (!Object.values(r).every(Number.isFinite) || r.start < 0 || r.start >= r.end || r.end > duration + 1e-6 || !Number.isInteger(r.pitch) || r.pitch < 0 || r.pitch > 127 || !Number.isInteger(r.velocity) || r.velocity < 1 || r.velocity > 127) throw Error('请检查音符：起止时间必须在音频范围内，音高为 0–127 整数，力度为 1–127 整数。');
    return r;
  }).sort((a,b) => a.start-b.start || a.pitch-b.pitch);
}
function midiBytes(notes) {
  const vlq = n => {let a=[n&127]; while ((n=Math.floor(n/128))>0) a.unshift((n&127)|128); return a;};
  const events=[];
  for (const n of notes) {events.push({t:Math.round(n.start*960),v:[0x90,n.pitch,n.velocity],order:1}); events.push({t:Math.max(Math.round(n.end*960),Math.round(n.start*960)+1),v:[0x80,n.pitch,0],order:0});}
  events.sort((a,b)=>a.t-b.t||a.order-b.order);let previous=0;
  const track=[0,255,81,3,7,161,32,0,192,24];
  for(const e of events){track.push(...vlq(e.t-previous),...e.v);previous=e.t;}
  track.push(0,255,47,0);const len=track.length;
  return new Uint8Array([77,84,104,100,0,0,0,6,0,0,0,1,1,224,77,84,114,107,(len>>>24)&255,(len>>>16)&255,(len>>>8)&255,len&255,...track]);
}
if (typeof module !== 'undefined') module.exports={validateNotes,midiBytes};
if (typeof document !== 'undefined') {
 const data=JSON.parse(document.getElementById('session-data').textContent);
 const notes=data.notes.map(n=>({...n,keep:data.mode!=='filter'||!n.suggested_remove}));
 const table=document.getElementById('notes'),error=document.getElementById('error'),canvas=document.getElementById('roll');
 const rejected=data.windows.filter(w=>w.reject).length;
 document.getElementById('status').textContent=`${data.duration.toFixed(1)} 秒，${notes.length} 个原始音符；${rejected} 个片段建议核对。当前${data.mode==='filter'?'采用筛选建议，仍可恢复全部音符':'保留原始音符供你核对'}。`;
 function draw(){const ctx=canvas.getContext('2d');ctx.clearRect(0,0,1000,180);ctx.font='12px sans-serif';ctx.fillStyle='#65768a';for(let t=0;t<=data.duration;t+=Math.max(1,Math.ceil(data.duration/10))){ctx.textAlign=t>=data.duration?'right':'left';ctx.fillText(t+'s',t/data.duration*980+5,176);}for(const n of notes){if(![n.start,n.end,n.pitch].every(x=>Number.isFinite(Number(x))))continue;ctx.fillStyle=n.keep?'#168977':'#bcc3ca';ctx.fillRect(n.start/data.duration*980+5,145-(n.pitch-28)*1.7,Math.max(2,(n.end-n.start)/data.duration*980),3);}}
 function render(){table.replaceChildren();notes.forEach(n=>{const tr=document.createElement('tr');if(n.suggested_remove)tr.className='suspect';const td=document.createElement('td'),keep=document.createElement('input');keep.type='checkbox';keep.checked=n.keep;keep.onchange=()=>{n.keep=keep.checked;draw();};td.append(keep);tr.append(td);for(const key of ['pitch','start','end','velocity']){const td=document.createElement('td'),input=document.createElement('input');input.type='number';input.step=['start','end'].includes(key)?'.001':'1';input.value=['start','end'].includes(key)?Number(n[key]).toFixed(3):n[key];input.setAttribute('aria-label',key);input.onchange=()=>{n[key]=Number(input.value);draw();};td.append(input);tr.append(td);}const hint=document.createElement('td');hint.textContent=n.suggested_remove?'建议核对':'';tr.append(hint);table.append(tr);});draw();}
 function download(blob,name){const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
 function exportWith(fn){try{error.textContent='';const ns=validateNotes(notes,data.duration);fn(ns);}catch(e){error.textContent=e.message;}}
 document.getElementById('all').onclick=()=>{notes.forEach(n=>n.keep=true);render();};
 document.getElementById('suggest').onclick=()=>{notes.forEach(n=>n.keep=!n.suggested_remove);render();};
 document.getElementById('add').onclick=()=>{const s=Math.min(document.getElementById('guitar').currentTime,Math.max(0,data.duration-.1));notes.push({start:s,end:Math.min(s+.25,data.duration),pitch:60,velocity:90,keep:true});render();};
 document.getElementById('json').onclick=()=>exportWith(ns=>download(new Blob([JSON.stringify({duration:data.duration,notes:ns},null,2)],{type:'application/json'}),'corrected-notes.json'));
 document.getElementById('midi').onclick=()=>exportWith(ns=>download(new Blob([midiBytes(ns)],{type:'audio/midi'}),'corrected.mid'));
 canvas.onclick=e=>{const rect=canvas.getBoundingClientRect();document.getElementById('guitar').currentTime=Math.max(0,Math.min(data.duration,(e.clientX-rect.left)/rect.width*data.duration));};
 render();
}
