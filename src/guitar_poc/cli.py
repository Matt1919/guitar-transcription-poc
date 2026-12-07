"""Local WAV -> editable note/MIDI prototype. Does not claim TAB arrangement."""
from pathlib import Path
import argparse,json,math,sys,shutil,html,hashlib
import numpy as np,soundfile as sf
from .engine import R,audio,Transcriber,GuitarDetector,reject,write_midi
def validate_notes(notes,duration):
 if not isinstance(notes,list):raise ValueError('notes must be a list')
 out=[]
 for i,n in enumerate(notes):
  if not isinstance(n,dict):raise ValueError(f'note {i}: expected object')
  s,e,p,v=n.get('start'),n.get('end'),n.get('pitch'),n.get('velocity',90)
  if not all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in [s,e,p,v]):raise ValueError(f'note {i}: finite numeric fields required')
  if not 0<=s<e<=duration+1e-6 or not 0<=p<=127 or int(p)!=p or not 1<=v<=127 or int(v)!=v:raise ValueError(f'note {i}: invalid time, pitch or velocity')
  out.append({'start':float(s),'end':float(e),'pitch':int(p),'velocity':int(v)})
 return sorted(out,key=lambda n:(n['start'],n['pitch'],n['end']))
def policy():
 p=R/'policy.json';expected=(R/'policy.sha256').read_text().strip()
 if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise ValueError('Frozen policy checksum mismatch')
 return json.loads(p.read_text())
def prepare_output(path):
 p=Path(path).resolve()
 if p.exists() and any(p.iterdir()):raise ValueError('Output folder must be new or empty; existing work is preserved')
 p.mkdir(parents=True,exist_ok=True);return p
def deliver(out,mix,stem,notes,features,name,mode):
 dur=len(mix)/16000;notes=validate_notes(notes,dur);p=policy()
 windows=[{**w,'reject':bool(reject(w,p))} for w in features['windows']]
 def suggested(n):return any(w['start']<=n['start']<w['end'] and w['reject'] for w in windows)
 enriched=[{**n,'suggested_remove':suggested(n)} for n in notes]
 selected=[n for n in notes if mode!='filter' or not suggested(n)]
 for filename,y in [('mixture.wav',mix),('guitar.wav',stem),('residual.wav',mix-stem)]:sf.write(out/filename,y,16000,subtype='PCM_16')
 for filename,y in [('raw.json',notes),('notes.json',selected),('detection.json',{'mode':mode,'policy':p,'windows':windows})]:(out/filename).write_text(json.dumps(y,indent=2),encoding='utf8')
 write_midi(notes,out/'raw.mid');write_midi(selected,out/'notes.mid')
 payload={'title':name,'duration':dur,'mode':mode,'notes':enriched,'windows':windows,'source':'editable transcription, not a validated beginner arrangement'}
 template=(R/'review-template.html').read_text(encoding='utf8')
 template=template.replace('__TITLE__',html.escape(name)).replace('__DATA__',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c'))
 (out/'review.html').write_text(template,encoding='utf8');shutil.copyfile(R/'editor.js',out/'editor.js')
 (out/'session.json').write_text(json.dumps({'input':name,'duration':dur,'mode':mode,'raw_notes':len(notes),'selected_notes':len(selected),'rejected_windows':sum(w['reject'] for w in windows),'policy_sha256':(R/'policy.sha256').read_text()},indent=2))
 print(json.dumps({'review':str(out/'review.html'),'raw_notes':len(notes),'selected_notes':len(selected),'mode':mode},ensure_ascii=False))
def analyze(args):
 out=prepare_output(args.out);mix=audio(args.input)
 if len(mix)<1600 or not np.isfinite(mix).all():raise ValueError('Need >=0.1 s of finite audio')
 # Use raw full-precision files internally; PCM previews are written only after inference.
 import torch,gc
 from .separator import load,read
 device='cuda' if torch.cuda.is_available() else None
 if device is None:raise RuntimeError('This prototype currently requires CUDA for Demucs/CLAP')
 fun,sr,ch=load('demucs');x=read(Path(args.input),sr).mean(0,keepdim=True).repeat(ch,1).cuda()
 with torch.inference_mode():stem=fun(x,None).mean(0).cpu().numpy()
 del fun,x;gc.collect();torch.cuda.empty_cache()
 sf.write(out/'guitar-full-precision.wav',stem,sr,subtype='FLOAT');stem=audio(out/'guitar-full-precision.wav')[:len(mix)]
 detector=GuitarDetector();features=detector(mix,stem);del detector;gc.collect();torch.cuda.empty_cache()
 notes=Transcriber()(out/'guitar-full-precision.wav')
 deliver(out,mix,stem,notes,features,Path(args.input).name,args.mode)
def apply(args):
 d=json.loads(Path(args.corrections).read_text(encoding='utf-8-sig'));duration=d.get('duration')
 if not isinstance(duration,(int,float)) or isinstance(duration,bool) or not math.isfinite(duration) or duration<=0:raise ValueError('Positive finite duration required')
 ns=validate_notes(d.get('notes'),duration);out=prepare_output(args.out)
 (out/'notes.json').write_text(json.dumps(ns,indent=2));write_midi(ns,out/'corrected.mid');print('SAVED',len(ns),'notes',out/'corrected.mid')
def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
 for command in ['analyze']:
  q=sub.add_parser(command);q.add_argument('input' if command=='analyze' else 'case');q.add_argument('--out',required=True);q.add_argument('--mode',choices=['review','filter'],default='filter')
 q=sub.add_parser('apply');q.add_argument('corrections');q.add_argument('--out',required=True)
 args=p.parse_args();{'analyze':analyze,'apply':apply}[args.command](args)
if __name__=='__main__':main()
