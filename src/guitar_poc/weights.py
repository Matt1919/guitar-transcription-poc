"""Download only the pinned official CLAP checkpoint, then verify its SHA256."""
from pathlib import Path
import os, hashlib, urllib.request

SHA256 = '51c68f12f9d7ea25fdaaccf741ec7f81e93ee594455410f3bca4f47f88d8e006'
URL = 'https://huggingface.co/spaces/Audio-AGI/AudioSep/resolve/main/checkpoint/music_speech_audioset_epoch_15_esc_89.98.pt'

def clap_checkpoint():
    from .engine import CACHE
    override = os.environ.get('GUITAR_POC_CLAP_CHECKPOINT')
    target = Path(override).expanduser() if override else CACHE/'clap/music_speech_audioset_epoch_15_esc_89.98.pt'
    if not target.exists():
        if override or os.environ.get('HF_HUB_OFFLINE') == '1':
            raise FileNotFoundError(f'CLAP checkpoint not found: {target}')
        target.parent.mkdir(parents=True,exist_ok=True)
        part = target.with_suffix('.download')
        print('Downloading official CLAP checkpoint (~2.35 GB).',flush=True)
        urllib.request.urlretrieve(URL,part)
        verify(part)
        part.replace(target)
    verify(target)
    return target

def verify(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(8*1024*1024),b''): h.update(chunk)
    if h.hexdigest()!=SHA256:
        raise ValueError('CLAP checkpoint checksum mismatch; refusing to load pickle weights')
