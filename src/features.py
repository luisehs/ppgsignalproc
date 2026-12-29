"""Heart rate and SDNN per segment. NaN means the segment is not reliable."""

import numpy as np

from .peaks import detect_beats
from .preprocess import bandpass, is_valid

SEGMENT_S = 10       # segment length; segments overlap by half
MAX_DEVIATION = 0.25  # an interval further than this from the median is dropped
MIN_KEPT = 0.70      # fraction of intervals that must remain
MIN_INTERVALS = 3


def _rate(beats, fs):
    """(heart rate in bpm, SDNN in s), or NaN if the beats are too irregular."""
    intervals = np.diff(beats) / fs
    if len(intervals) >= MIN_INTERVALS:
        median = np.median(intervals)
        ok = np.abs(intervals - median) < MAX_DEVIATION * median
        if ok.mean() >= MIN_KEPT and ok.sum() >= MIN_INTERVALS:
            return float(60 / intervals[ok].mean()), float(intervals[ok].std())
    return float("nan"), float("nan")


def extract_features(signal, fs, method="elgendi"):
    """One dict per 10 s segment, or None if the signal has gaps or is flat.

    `method` is the beat detector, one of `peaks.METHODS`.
    """
    if not is_valid(signal):
        return None
    beats = detect_beats(bandpass(signal, fs), fs, method)
    length = int(SEGMENT_S * fs)
    rows = []
    for start in range(0, len(signal) - length + 1, length // 2):
        inside = beats[(beats >= start) & (beats < start + length)]
        hr, sdnn = _rate(inside, fs)
        rows.append({"start_s": start / fs, "end_s": (start + length) / fs,
                     "n_beats": len(inside), "hr": hr, "sdnn": sdnn})
    return rows
