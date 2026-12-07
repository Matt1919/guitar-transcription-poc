# Third-party components

| Component | Use | Code license / source |
| --- | --- | --- |
| [Demucs](https://github.com/facebookresearch/demucs), 4.1.0 | Six-source guitar extraction (`htdemucs_6s`) | MIT; installed separately |
| [Basic Pitch](https://github.com/spotify/basic-pitch), 0.4.0 | Polyphonic note transcription via ONNX | Apache 2.0; installed separately with its model |
| [AudioSep](https://github.com/Audio-AGI/AudioSep) CLAP encoder | Guitar-vs-other text/audio similarity | MIT; encoder subset vendored from commit `944583f18b84589dc965de3ad77525c945334252` |
| [LAION CLAP](https://github.com/LAION-AI/CLAP) | Underlying audio/text architecture and checkpoint | Upstream repository uses CC0 1.0; included through AudioSep |
| [OpenCLIP](https://github.com/mlfoundations/open_clip) / [OpenAI CLIP](https://github.com/openai/CLIP) | Upstream model utilities and tokenizer lineage | MIT notices retained in `src/guitar_poc/vendor/` |

## Vendored source changes

`src/guitar_poc/vendor/` contains AudioSep's CLAP encoder, `open_clip` directory and two audio-feature routines extracted from `models/CLAP/training/data.py`. Training/data-loader imports were omitted. Import paths are package-relative. The pretrained factory permits `weights_only=False` only for the official CLAP checkpoint that our loader verifies first; it removes the legacy, nonpersistent `text_branch.embeddings.position_ids` buffer before strict state loading. Numba's Unix `/tmp/` setting was replaced with `setdefault` and a portable temporary directory. Upstream license notices are preserved alongside this code.

## Checkpoints and scope

No downloaded Demucs or CLAP weights are redistributed in this repository. Demucs obtains weights from [adefossez/HTDemucs-6s](https://huggingface.co/adefossez/HTDemucs-6s). CLAP uses the [official AudioSep-hosted checkpoint](https://huggingface.co/spaces/Audio-AGI/AudioSep/blob/main/checkpoint/music_speech_audioset_epoch_15_esc_89.98.pt), verified with SHA256 `51c68f12f9d7ea25fdaaccf741ec7f81e93ee594455410f3bca4f47f88d8e006`. RoBERTa resources are obtained through Transformers.

Upstream code, model weights, training data and input recordings are distinct rights categories. The HTDemucs-6s model card did not expose an explicit license field when checked for this release; this project does not infer a blanket commercial checkpoint license from the Demucs code license. Consult checkpoint providers before commercial deployment. Banquet weights, full datasets and commercial recordings are excluded.

The new application code is MIT-licensed; that license does not replace upstream or sample licenses. Sample-specific credits are in [ATTRIBUTION.md](ATTRIBUTION.md).
