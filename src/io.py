"""Read a signal and cut it into windows."""

import numpy as np


def read_wfdb(record, channel="PLETH", start_s=0.0, end_s=None):
    """Read one channel of a local WFDB record. Returns (signal, fs); gaps are NaN."""
    import wfdb  # optional dependency

    fs = wfdb.rdheader(str(record)).fs
    rec = wfdb.rdrecord(str(record), sampfrom=int(start_s * fs),
                        sampto=None if end_s is None else int(end_s * fs),
                        channel_names=[channel])
    if rec.p_signal is None or rec.p_signal.shape[1] == 0:
        raise ValueError(f"channel {channel!r} not found in {record}")
    return rec.p_signal[:, 0], fs


def split_windows(signal, fs, length_s=60.0):
    """Consecutive windows as an array [n_windows, n_samples]; the remainder is dropped."""
    x = np.asarray(signal)
    n = int(round(length_s * fs))
    return x[:len(x) // n * n].reshape(-1, n)
