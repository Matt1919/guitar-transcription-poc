from pathlib import Path
import json,hashlib,sys,argparse
import numpy as np,pandas as pd
R=Path(__file__).resolve().parent;LAB=R.parent;sys.path.insert(0,str(LAB))
from evaluate import note_metrics
from engine import note_arrays,reject
def rows(split):
 cs=json.loads((R/'cases/manifest.json').read_text())['cases'];out=[]
 for c in cs:
  if c['split']!=split:continue
  folder=R/'results'/c['id'];feature=json.loads((folder/'features.json').read_text());ns=json.loads((folder/'raw.json').read_text())
  ref=json.loads((R/c['notes']).read_text());mix=json.loads((folder/'mixture.json').read_text())
  raw=note_metrics(ref,note_arrays(ns,10));mixed=note_metrics(ref,note_arrays(mix,10))
  out.append({**c,**{k:v for k,v in feature.items() if k!='windows'},'raw_f1':raw['note_f1'],'raw_count':raw['predicted_notes'],'mix_f1':mixed['note_f1'],'mix_count':mixed['predicted_notes']})
 return pd.DataFrame(out)
def stats(df,policy):
 r=(df.energy_db<policy['energy_db'])|(df.clap_margin<policy['clap_margin']);pos=df.present;neg=~pos
 rawfalse=int(df.loc[neg,'raw_count'].sum());afterfalse=int(df.loc[neg & ~r,'raw_count'].sum())
 return {'positive_clips':int(pos.sum()),'absent_clips':int(neg.sum()),'retained_positive_clips':int((pos & ~r).sum()),'rejected_absent_clips':int((neg & r).sum()),'positive_recall':float((~r[pos]).mean()),'absent_rejection_rate':float(r[neg].mean()),'false_notes_before':rawfalse,'false_notes_after':afterfalse,'false_note_reduction':float(1-afterfalse/rawfalse) if rawfalse else 0.,'positive_f1_before':float(df.loc[pos,'raw_f1'].mean()),'positive_f1_after':float((df.raw_f1*(~r)).loc[pos].mean()),'rejected_ids':list(df.loc[r,'id'])}
def calibrate():
 path=R/'policy.json'
 if path.exists():raise RuntimeError('Policy already frozen; do not retune after test evaluation.')
 df=rows('calibration');allrows=[]
 for energy in [-80,-60,-50,-40,-35,-30,-25,-20,-15]:
  for margin in [-1]+[round(x/100,2) for x in range(-20,16)]:
   p={'energy_db':energy,'clap_margin':margin};s=stats(df,p)
   feasible=s['positive_recall']>=.975 and s['positive_f1_before']-s['positive_f1_after']<=.02
   allrows.append({**p,**s,'feasible':feasible})
 valid=[r for r in allrows if r['feasible']];assert valid
 best=sorted(valid,key=lambda r:(-r['false_note_reduction'],-r['positive_recall'],-r['positive_f1_after'],r['energy_db'],r['clap_margin']))[0]
 policy={k:best[k] for k in ['energy_db','clap_margin']};policy.update({'version':1,'calibration_only':True,'score_kind':'cosine margin, not probability','rule':'reject if energy_db < threshold OR clap_margin < threshold','calibration':best,'prompts_source':'engine.py'})
 path.write_text(json.dumps(policy,indent=2));(R/'policy.sha256').write_text(hashlib.sha256(path.read_bytes()).hexdigest())
 pd.DataFrame(allrows).to_csv(R/'results/calibration-grid.csv',index=False);print(json.dumps(policy,indent=2))
def evaluate():
 p=R/'policy.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==(R/'policy.sha256').read_text();policy=json.loads(p.read_text())
 test=rows('test');s=stats(test,policy)
 passed=s['false_note_reduction']>=.5 and s['positive_recall']>=.95 and s['positive_f1_before']-s['positive_f1_after']<=.02
 for split in ['calibration','test']:
  df=rows(split);df['rejected']=(df.energy_db<policy['energy_db'])|(df.clap_margin<policy['clap_margin']);df['gated_f1']=df.raw_f1*(~df.rejected);df['gated_count']=df.raw_count*(~df.rejected);df.to_csv(R/'results'/f'{split}-scores.csv',index=False)
 old=json.loads((LAB/'cases/manifest.json').read_text())['cases'];oldmetrics=pd.read_csv(LAB/'results/metrics.csv');reg=[]
 for c in old:
  f=json.loads((R/'results/regression'/(c['id']+'.json')).read_text());row=oldmetrics[(oldmetrics['case']==c['id'])&(oldmetrics.model=='demucs')].iloc[0];r=reject(f,policy)
  reg.append({'id':c['id'],'kind':c['kind'],'present':c['kind']!='absent','energy_db':f['energy_db'],'clap_margin':f['clap_margin'],'rejected':r,'raw_f1':row.note_f1,'gated_f1':0 if r else row.note_f1,'raw_notes':int(row.predicted_notes),'gated_notes':0 if r else int(row.predicted_notes)})
 pd.DataFrame(reg).to_csv(R/'results/regression-scores.csv',index=False)
 # Regression is descriptive; this domain remains an exploratory prototype even if new-set gate passes.
 result={'test':s,'new_test_acceptance_passed':passed,'default_mode':'filter' if passed else 'review','policy_sha256':(R/'policy.sha256').read_text(),'test_group_count':8,'note':'No threshold changed after test evaluation; old 20 cases are regression, not fresh test.'}
 (R/'results/summary.json').write_text(json.dumps(result,indent=2));(R/'deployment.json').write_text(json.dumps({'default_mode':result['default_mode'],'policy_sha256':result['policy_sha256'],'scope':'controlled guitar prototype; raw output always preserved'},indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('phase',choices=['calibrate','evaluate']);a=p.parse_args();calibrate() if a.phase=='calibrate' else evaluate()
