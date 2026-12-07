from pathlib import Path
import json,hashlib,sys
import numpy as np,soundfile as sf,yaml
from scipy.signal import fftconvolve
R=Path(__file__).resolve().parent;LAB=R.parent;sys.path.insert(0,str(LAB))
from build_cases import read,rms,crop
SR=16000;N=SR*10
def segment(x):
 starts=range(0,max(1,len(x)//SR-10+1),2)
 start=max(starts,key=lambda s:rms(crop(x,s,10)))
 return crop(x,start,10),start
def main():
 out=R/'cases';out.mkdir(exist_ok=True)
 old=json.loads((LAB/'cases/manifest.json').read_text())['cases'];used={c['source'].get(k) for c in old for k in ['recording','second_recording','query_recording']}
 vocals=json.loads((R/'vocals/manifest.json').read_text())['recordings']
 rng=np.random.default_rng(20261208);cases=[]
 for split,performers,tracks in [('calibration',('00','01','02'),range(13,17)),('test',('03','04','05'),range(17,21))]:
  pool=[p for p in sorted((LAB/'data/annotations').glob('*.jams')) if p.stem not in used and p.stem[:2] in performers]
  pool=[p for p in pool if json.loads(p.read_text())['file_metadata']['duration']>=12]
  chosen=[pool[k] for k in rng.choice(len(pool),8,replace=False)]
  voices=[v for v in vocals if v['split']==split]
  backgrounds=[]
  for ti in tracks:
   folder=LAB/'data/slakh/babyslakh_16k'/f'Track{ti:05d}';meta=yaml.safe_load((folder/'metadata.yaml').read_text())
   keys=[k for k,v in meta['stems'].items() if v['inst_class']!='Guitar' and (folder/'stems'/(k+'.wav')).exists()]
   xs=[read(folder/'stems'/(k+'.wav')) for k in keys];length=max(map(len,xs))
   bg,start=segment(sum(np.pad(x,(0,length-len(x))) for x in xs));backgrounds.append((bg,folder.name,start,keys))
  for i,p in enumerate(chosen):
   group=f'{split[:3]}{i+1:02d}';j=json.loads(p.read_text());g,start=segment(read(LAB/'data/guitarset'/(p.stem+'_mic.wav')))
   ns=[[float(n['time']-start),float(min(10,n['time']+n['duration']-start)),int(round(n['value']))] for a in j['annotations'] if a['namespace']=='note_midi' for n in a['data'] if start+.1<=n['time']<start+9.9 and n['duration']>0]
   voice=voices[i%len(voices)];v,vs=segment(read(R/voice['path']));v=v/rms(v)*rms(g)
   bg,bname,bs,keys=backgrounds[i%4];bg=bg/rms(bg)*rms(g)
   ir=np.zeros(SR//2);ir[0]=1
   for delay,amp in [(.031,.45),(.073,.3),(.149,.2),(.277,.12),(.41,.07)]:ir[round(delay*SR)]=amp
   rev=fftconvolve(g,ir)[:N];rev*=rms(g)/rms(rev)
   dist=np.tanh(g/(rms(g)+1e-8)*2.5);dist*=rms(g)/rms(dist)
   variants=[('plain',g,bg),('vocal',g,bg+v),('weak',g*10**(-12/20),bg+v),('reverb',rev,bg+v),('distorted',dist,bg+v),('absent_vocal',np.zeros(N),bg+v),('absent_music',np.zeros(N),bg)]
   for kind,target,back in variants:
    cid=f'{group}_{kind}';dest=out/cid;dest.mkdir(exist_ok=True);mix=target+back;gain=.9/max(np.max(np.abs(mix)),1e-8)
    sf.write(dest/'mixture.wav',mix*gain,SR,subtype='FLOAT');sf.write(dest/'target.wav',target*gain,SR,subtype='FLOAT')
    notes=ns if not kind.startswith('absent') else [];(dest/'notes.json').write_text(json.dumps(notes))
    cases.append({'id':cid,'group':group,'split':split,'kind':kind,'present':not kind.startswith('absent'),'seconds':10,'mixture':f'cases/{cid}/mixture.wav','target':f'cases/{cid}/target.wav','notes':f'cases/{cid}/notes.json','guitar_recording':p.stem,'guitarist':p.stem[:2],'guitar_start':start,'vocal_singer':voice['singer'],'vocal_member':voice['member'],'vocal_start':vs,'background_track':bname,'background_start':bs,'background_stems':keys,'gain':float(gain)})
   print('GROUP',group,p.stem,voice['singer'],bname,flush=True)
 assert len(cases)==112
 for key in ['guitar_recording','guitarist','vocal_singer','background_track']:
  assert not {c[key] for c in cases if c['split']=='calibration'}.intersection({c[key] for c in cases if c['split']=='test'}),key
 assert not used.intersection(c['guitar_recording'] for c in cases)
 data={'seed':20261208,'cases':cases};path=out/'manifest.json';path.write_text(json.dumps(data,indent=2),encoding='utf8')
 (out/'manifest.sha256').write_text(hashlib.sha256(path.read_bytes()).hexdigest())
 print('FROZEN',len(cases),flush=True)
if __name__=='__main__':main()
