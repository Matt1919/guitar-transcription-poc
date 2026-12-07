# Evaluation record

This folder preserves the existing controlled-mixture experiment. The public release does not train a model or retune its gate.

- 112 ten-second clips: 56 calibration and 56 test, formed from 16 GuitarSet performances and seven conditions per performance.
- Conditions: plain guitar with background; added singing; guitar at -12 dB; added synthetic reverberation; tanh distortion; background plus singing without guitar; background alone.
- Calibration guitarists 00–02 and test guitarists 03–05; vocal singers and BabySlakh background tracks also split by identity. Sources within each split are reused across conditions, especially negative examples. Clip counts are not independent-song counts.
- Energy threshold -40 dB and CLAP cosine margin 0.02 selected only on calibration data, then frozen. A clip/window is rejected when either value is below threshold. Similarity is not a calibrated probability.
- Onset F1 uses pitch tolerance 50 cents, onset tolerance 50 ms, no offset requirement; events near the first/last 0.1 s are excluded consistently. Each positive clip has equal weight in the mean.

`test-scores.csv` gives per-clip results. `summary.json` contains the aggregate: 39/40 positives retained, 16/16 no-guitar clips rejected, 618 → 0 false notes on those negatives, mean positive onset F1 0.526 → 0.520. The known false rejection is `tes03_weak` and is included in the browser demo.

`regression-scores.csv` describes a separate, older 20-case exploratory set. Its `20_absent` example retains 231 false notes; two synthetic positives are rejected. This set is descriptive regression evidence, not a fresh held-out test. The gate is therefore useful for review but unreliable as a universal guitar-presence detector.

`cases.json` records source IDs, excerpts, transformations and splits. `calibration-grid.csv` contains 333 threshold candidates. The policy file and checksum are packaged in `src/guitar_poc/`. `reference/` preserves the original dataset-construction and scoring scripts as provenance; they depend on the original research workspace and full source datasets and are **not standalone reproduction commands**. This compact release supports rerunning inference on the three bundled samples, not regenerating all benchmark assets from one command.

The demo uses PCM16 previews; original benchmark inference used floating-point audio. Model/data licenses and sample provenance are linked from the root README.
