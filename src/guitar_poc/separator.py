from pathlib import Path
import numpy as np, soundfile as sf, torch, torchaudio.functional as AF
def read(path,sr):
    y,r=sf.read(path,dtype='float32',always_2d=True)
    x=torch.from_numpy(y.T)
    if r!=sr:x=AF.resample(x,r,sr)
    return x

def ola(x,fun,sr,seconds,hop_seconds):
    size=int(sr*seconds); hop=int(sr*hop_seconds); n=x.shape[-1]
    x=torch.nn.functional.pad(x,(size,size),mode='reflect')
    out=torch.zeros_like(x); norm=torch.zeros(x.shape[-1],device=x.device)
    win=torch.hann_window(size,device=x.device)
    for start in range(0,x.shape[-1]-size+1,hop):
        out[...,start:start+size]+=fun(x[...,start:start+size])*win
        norm[start:start+size]+=win
    return (out/norm.clamp_min(1e-8))[...,size:size+n]

def load(name):
    if name=='demucs':
        from demucs.pretrained import get_model
        from demucs.apply import apply_model
        net=get_model('htdemucs_6s').eval().cuda()
        def run(x,q):
            # Official CLI normalization and inverse normalization.
            ref=x.mean(0); mu=ref.mean(); sd=ref.std().clamp_min(1e-8)
            y=apply_model(net,((x-mu)/sd)[None],shifts=0,split=True,overlap=.25,progress=False,device='cuda')[0]
            return (y*sd+mu)[net.sources.index('guitar')]
        return run,44100,2
    raise ValueError(name)
