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
