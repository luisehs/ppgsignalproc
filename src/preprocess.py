"""Validity check and band-pass filter."""

import numpy as np
from scipy.signal import butter, filtfilt


def is_valid(signal):
    """False if the signal has NaN/Inf or is flat."""
    x = np.asarray(signal, dtype=float)
    return bool(np.all(np.isfinite(x)) and np.ptp(x) > 0)


def bandpass(signal, fs):
    """0.5-8 Hz Butterworth band-pass, zero-phase so beat timing is not shifted."""
    b, a = butter(4, [0.5, 8.0], btype="band", fs=fs)
    return filtfilt(b, a, np.asarray(signal, dtype=float))
