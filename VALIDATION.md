# Release validation — 7 December 2026

This is installation / integration evidence for v0.1.0, separate from the [model evaluation](evaluation/README.md).

| Check | Observed result |
| --- | --- |
| Fresh environment | Python 3.11.15 virtual environment, `include-system-site-packages = false` |
| Package installation | Installed through pip as a built wheel; imports resolved from the new environment's `site-packages` |
| Dependency consistency | `pip check`: **No broken requirements found** |
| GPU | NVIDIA GeForce RTX 5070, PyTorch 2.11.0+cu128, CUDA 12.8 |
| Full inference | Installed CLI processed bundled `tes01_vocal/mixture.wav`; 51 raw and 51 selected notes; 10-second previews and valid MIDI / review page produced |
| Measured integration runtime | 46.174 s for this one launch, including model loading; not a throughput benchmark |
| Editing round trip | Browser-edited JSON converted by the installed CLI to a 51-note MIDI file |
| Core tests | 4 passed: invalid edits, MIDI round trip, preservation of existing output, frozen-policy thresholds / checksum |
| Sample provenance | SHA256 checked for all 9 bundled WAV previews |
| Browser interactions | Actual Chrome: playback, pitch editing, removal/addition, JSON/MIDI export and re-parse, invalid-pitch rejection, recovery of weak-guitar notes, absent-guitar filtering |
| Small screen | 390 px viewport, no horizontal page overflow |

Official model artifacts were reused from an existing download cache, with the CLAP checkpoint hash rechecked. This verifies a **clean Python installation and real inference**, but does not claim a completely empty-cache download test. The published static samples retain the original benchmark outputs; rerunning a quantized preview need not be bit-identical.

The first installation attempt in a deeply nested Windows path failed while extracting TensorFlow headers. Repeating the installation in a short path succeeded without changing operating-system settings. The README now explains this constraint. TensorFlow is present to satisfy Basic Pitch's declared dependencies; the transcriber explicitly uses ONNX.

Machine-readable evidence and the sanitized dependency snapshot are in [validation/](validation/). To run the package-level tests after installation:

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
```
