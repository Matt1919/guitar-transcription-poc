# Sample attribution and provenance

The three demo examples are **controlled research mixtures**, not recordings of a single ensemble or commercial-song excerpts. Source recordings and the bundled derived WAV / MIDI / JSON examples are provided under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). No source creator endorses this project.

## Source credits

| Dataset / title | Creators | Source and license |
| --- | --- | --- |
| GuitarSet, version 1.1.0 | Qingyang Xi, Rachel M. Bittner, Johan Pauwels, Xuzhou Ye, Juan P. Bello | [Zenodo record 3371780](https://zenodo.org/records/3371780), CC BY 4.0 |
| BabySlakh, a subset of Slakh2100 (Synthesized Lakh) | Ethan Manilow, Gordon Wichern, Prem Seetharaman, Jonathan Le Roux | [Zenodo record 4603870](https://zenodo.org/records/4603870), CC BY 4.0 |
| VocalSet: A Singing Voice Dataset | Julia Wilkins, Prem Seetharaman, Alison Wahl, Bryan Pardo | [Zenodo record 1442513](https://zenodo.org/records/1442513), CC BY 4.0; audio taken from the record's `VocalSet11.zip` archive |

Adaptation / mixture construction / inference outputs: **Andy Wang, Guitar Transcription PoC, 2026**. Retain these dataset credits, links, license link and modification notice when redistributing the samples. Dataset licensing does not establish rights to arbitrary third-party recordings supplied to the tool.

## Exact excerpts

All intervals below are in seconds, with an inclusive start and exclusive end.

| Sample | GuitarSet microphone recording | VocalSet archive member | BabySlakh background |
| --- | --- | --- | --- |
| `tes01_vocal` | `04_BN3-119-G_solo_mic.wav`, [10, 20) | `FULL/female3/scales/straight/f3_scales_straight_a.wav`, [0, 10) | `Track00017`, [122, 132), stems S00, S01, S02, S05, S07, S08, S10 |
| `tes03_weak` | `04_BN3-119-G_comp_mic.wav`, [4, 14) | `FULL/female4/excerpts/straight/f4_caro_straight.wav`, [0, 10) | `Track00019`, [136, 146), stems S00, S01, S02, S03, S04, S06, S07, S08, S11, S12, S13, S14 |
| `tes01_absent_vocal` | **No guitar audio included** | `FULL/female3/scales/straight/f3_scales_straight_a.wav`, [0, 10) | Same Track00017 excerpt and stems as above |

## Modifications

Audio was converted to mono at 16 kHz and cropped to 10 seconds. Selected non-guitar BabySlakh stems were summed. Background and vocal RMS levels were matched to the reference guitar RMS. For `tes03_weak`, the guitar was attenuated by 12 dB before mixing. For the absent-guitar example, the guitar was omitted (its recording ID in the manifest identifies the level-reference group only).

Each mixture was peak-normalized to 0.9 in floating point. Demucs produced the guitar estimate; residual audio is mixture minus guitar estimate. These three previews were encoded as PCM16 WAV. Basic Pitch generated raw note events from the full-precision guitar stem; a frozen CLAP / energy gate produced the initial selection. MIDI / JSON are **estimated derivatives**, not authoritative GuitarSet annotations or human-authored arrangements.

The [machine-readable manifest](demo/samples/manifest.json) records IDs, crop offsets, selected stems, mixture gains and SHA256 hashes of all bundled audio previews. PCM16 demo inputs are slightly quantized relative to the original floating-point benchmark mixtures, so rerunning inference can differ from cached sample events.

## Suggested acknowledgement for presentations

“Guitar Transcription PoC — Andy Wang. Demo mixtures and derived outputs use GuitarSet (Xi et al.), BabySlakh / Slakh2100 (Manilow et al.) and VocalSet (Wilkins et al.), licensed CC BY 4.0. Audio has been cropped, remixed and processed. Model outputs are experimental.”
