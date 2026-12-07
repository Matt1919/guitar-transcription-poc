"""Shared inference and gate primitives for benchmark and local prototype."""
from pathlib import Path
import os,sys,json,contextlib,io,math
import numpy as np,soundfile as sf
from scipy.signal import resample_poly
R=Path(__file__).resolve().parent
CACHE=Path(os.environ.get('GUITAR_POC_CACHE',Path.home()/'.cache/guitar-poc')).resolve()
CACHE.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('HF_HOME',str(CACHE/'huggingface'))
os.environ.setdefault('TORCH_HOME',str(CACHE/'torch'))
os.environ.setdefault('NUMBA_CACHE_DIR',str(CACHE/'numba'))
PROMPTS_GUITAR=['The sound of an acoustic guitar.','The sound of an electric guitar.','The sound of a guitar playing music.']
PROMPTS_OTHER=['The sound of a piano.','The sound of drums.','The sound of a bass guitar.','The sound of a violin.','The sound of a synthesizer.','The sound of a person singing.','The sound of a person speaking.','The sound of noise.','The sound of a flute.']
def audio(path,sr=16000):
 y,rate=sf.read(path,dtype='float32',always_2d=True);y=y.mean(1)
 if rate!=sr:
  g=math.gcd(rate,sr);y=resample_poly(y,sr//g,rate//g)
 return y
def energy_db(mix,stem):return float(10*np.log10((np.sum(stem.astype('float64')**2)+1e-20)/(np.sum(mix.astype('float64')**2)+1e-20)))
def reject(feature,policy):
 return feature.get('silent',False) or feature['energy_db']<policy['energy_db'] or feature['clap_margin']<policy['clap_margin']
class Transcriber:
 def __init__(self):
  from basic_pitch import build_icassp_2022_model_path, FilenameSuffix
  ICASSP_2022_MODEL_PATH=build_icassp_2022_model_path(FilenameSuffix.onnx)
  from basic_pitch.inference import Model,predict
  import onnxruntime as ort
  self.predict=predict;self.model=Model(ICASSP_2022_MODEL_PATH)
  opt=ort.SessionOptions();opt.intra_op_num_threads=4;opt.inter_op_num_threads=1
  self.model.model=ort.InferenceSession(str(ICASSP_2022_MODEL_PATH),sess_options=opt,providers=['CPUExecutionProvider'])
 def __call__(self,path):
  dur=sf.info(path).duration
  with contextlib.redirect_stdout(io.StringIO()):
   _,_,events=self.predict(path,self.model,onset_threshold=.5,frame_threshold=.3,minimum_note_length=127.70)
  return [{'start':float(s),'end':min(float(e),dur),'pitch':int(p),'velocity':max(1,min(127,round(float(a)*127)))} for s,e,p,a,*_ in events if 0<=s<dur and e>s]
class GuitarDetector:
 def __init__(self,device='cuda'):
  import torch,random
  torch.set_num_threads(6);torch.manual_seed(20261208);random.seed(20261208);np.random.seed(20261208)
  from .vendor.clap_encoder import CLAP_Encoder
  from .weights import clap_checkpoint
  self.encoder=CLAP_Encoder(pretrained_path=str(clap_checkpoint())).eval()
  self.encoder.model.to(device);self.torch=torch
  with torch.inference_mode():self.text=self.encoder.get_query_embed(modality='text',text=PROMPTS_GUITAR+PROMPTS_OTHER)
 def __call__(self,mix,stem,sr=16000):
  # Identical 10-second deterministic windows in calibration, evaluation and app.
  t=self.torch;windows=[]
  with t.inference_mode():
   for offset in range(0,len(stem),sr*10):
    m=mix[offset:offset+sr*10];x=stem[offset:offset+sr*10]
    if not len(x):continue
    power=float(np.mean(x.astype('float64')**2))
    if power<1e-14:
     windows.append({'start':offset/sr,'end':(offset+len(x))/sr,'energy_db':energy_db(m,x),'clap_margin':-1.,'guitar_similarity':0.,'other_similarity':0.,'silent':True});continue
    x=np.pad(x,(0,sr*10-len(x)));g=math.gcd(sr,32000);x=resample_poly(x,32000//g,sr//g).astype('float32')
    emb=self.encoder.get_query_embed(modality='audio',audio=t.from_numpy(x)[None]);scores=(emb@self.text.T)[0].cpu().numpy()
    gp=float(np.max(scores[:3]));op=float(np.max(scores[3:]))
    windows.append({'start':offset/sr,'end':min((offset+sr*10)/sr,len(stem)/sr),'energy_db':energy_db(m,stem[offset:offset+len(m)]),'clap_margin':gp-op,'guitar_similarity':gp,'other_similarity':op,'top_other':PROMPTS_OTHER[int(np.argmax(scores[3:]))]})
  return {'energy_db':energy_db(mix,stem),'clap_margin':max(w['clap_margin'] for w in windows),'windows':windows}
def note_arrays(notes,duration):
 return [[n['start'],n['end'],n['pitch']] for n in notes if .1<=n['start']<duration-.1]
def write_midi(notes,path):
 import pretty_midi
 midi=pretty_midi.PrettyMIDI();inst=pretty_midi.Instrument(24,name='Guitar transcription')
 for n in notes:
  inst.notes.append(pretty_midi.Note(velocity=int(n.get('velocity',90)),pitch=int(n['pitch']),start=float(n['start']),end=float(n['end'])))
 midi.instruments.append(inst);midi.write(str(path))
