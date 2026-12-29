# ppgsignalproc

General PPG signal processing: **a signal and its sampling rate in, numbers out**. It knows nothing about diseases, labels, cohorts or text.

> Status (2026-12-29): version 0.3, with a corrected beat detector and optional NeuroKit2 detectors.

## Usage
```python
import ppgsignalproc as pp

signal, fs = pp.read_wfdb("path/to/record", channel="PLETH", end_s=3600)
for window in pp.split_windows(signal, fs):   # 60 s windows
    rows = pp.extract_features(window, fs)
```
`rows` has one dict per 10 s segment (50 % overlap), or is `None` if the window has gaps or is flat:

| Field | Meaning |
|---|---|
| `start_s`, `end_s` | position in the window |
| `n_beats` | beats detected |
| `hr` | heart rate (bpm); `NaN` if the beats are too irregular |
| `sdnn` | SD of the beat intervals (s); `NaN` in the same cases |

To try another beat detector: `pp.extract_features(window, fs, method="nk_msptdfast")`.

| `method` | Detector | MAE (bpm) | `NaN` | Time per window |
|---|---|---|---|---|
| `elgendi` (default) | built in | 1.65 | 13.0 % | 8 ms |
| `nk_elgendi` | NeuroKit2, Elgendi 2013 | 1.65 | 12.8 % | 23 ms |
| `nk_msptdfast` | NeuroKit2, MSPTDfast (Charlton 2025) | 2.05 | 10.9 % | 106 ms |

Heart rate against the bedside monitor: 107 records, 641 windows, error on the 3,290 segments kept by all. NeuroKit2 0.3.0. The filter and the rejection rule are the same for all.

Use `pp.bandpass(signal, fs)` for the filtered signal, for example in a figure.

The files are in `src/`, so install the package to import it as `ppgsignalproc`: `pip install -e .` (add `[wfdb]` to read WFDB records, `[neurokit]` for the `nk_*` methods).

## Modules (`src/`)
| File | Role |
|---|---|
| `io.py` | read one WFDB channel, cut into windows |
| `preprocess.py` | validity check, 0.5-8 Hz band-pass |
| `peaks.py` | beat detection (Elgendi-style, two moving averages) |
| `features.py` | heart rate and SDNN per segment |

The settings are constants at the top of each file.

## Accuracy
Against the bedside monitor (179 records, 10 s segments kept by both methods): mean absolute heart rate error 1.8 bpm, against 3.9 bpm for the original code. About 12 % of segments are returned as `NaN`.

## Limits
- `sdnn` has not been validated against ECG, and 10 s is very short for variability.
- Irregular rhythms can be rejected as if they were noise.

## Tests
`python -m pytest`

Started from the signal code of the MSc thesis (repo `sepsisThesis`, commit `f3f77e1`), which is not included here.
