"""Beat detection: built-in two moving averages (Elgendi et al., 2013) or NeuroKit2."""

import numpy as np

PEAK_S = 0.111     # about the width of the systolic peak
BEAT_S = 0.667     # about the length of one beat
OFFSET = 0.02      # ignores low-level noise
MIN_GAP_S = 0.3    # minimum time between beats (200 bpm)

# our name -> method of neurokit2.ppg_findpeaks
# ("bishop" is left out: about 46 s for one 60 s window)
NEUROKIT = {"nk_elgendi": "elgendi", "nk_msptdfast": "charlton"}
METHODS = ("elgendi", *NEUROKIT)


def detect_beats(filtered, fs, method="elgendi"):
    """Sample index of each systolic peak in a band-passed signal.

    "elgendi" is built in; the "nk_*" methods need NeuroKit2.
    """
    x = np.asarray(filtered, dtype=float)
    if method == "elgendi":
        return _elgendi(x, fs)
    if method in NEUROKIT:
        import neurokit2 as nk  # optional dependency

        found = nk.ppg_findpeaks(x, sampling_rate=fs, method=NEUROKIT[method])
        return np.asarray(found["PPG_Peaks"], dtype=int)
    raise ValueError(f"method must be one of {METHODS}")


def _elgendi(x, fs):
    energy = np.clip(x, 0, None) ** 2

    def average(seconds):
        n = int(seconds * fs) | 1  # odd, so the average is centred
        return np.convolve(energy, np.ones(n) / n, "same")

    block = average(PEAK_S) > average(BEAT_S) + OFFSET * energy.mean()
    edges = np.diff(np.r_[0, block.astype(int), 0])
    beats = []
    for start, end in zip(np.where(edges == 1)[0], np.where(edges == -1)[0]):
        if end - start < int(PEAK_S * fs):
            continue
        peak = start + int(np.argmax(x[start:end]))
        if not beats or peak - beats[-1] > MIN_GAP_S * fs:
            beats.append(peak)
    return np.array(beats, dtype=int)
