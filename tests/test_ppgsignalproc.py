import numpy as np
import pytest

import ppgsignalproc as pp

FS = 125


def pulse(hr, fs=FS, seconds=60, scale=1.0, dicrotic=0.3, seed=0):
    """Pulse train with a dicrotic wave, slow baseline and noise."""
    t = np.arange(int(fs * seconds)) / fs
    phase = (t * hr / 60) % 1
    x = np.exp(-((phase - 0.25) / 0.09) ** 2)
    x += dicrotic * np.exp(-((phase - 0.58) / 0.09) ** 2)
    x += 0.15 * np.sin(2 * np.pi * 0.25 * t)
    x += np.random.default_rng(seed).normal(0, 0.02, len(t))
    return x * scale


@pytest.mark.parametrize("hr", [45, 60, 80, 120, 160])
@pytest.mark.parametrize("fs", [100, 125, 250])
def test_heart_rate(hr, fs):
    rows = pp.extract_features(pulse(hr, fs), fs)
    assert len(rows) == 11
    assert all(abs(r["hr"] - hr) < 2 for r in rows)


@pytest.mark.parametrize("method", [m for m in pp.METHODS if m.startswith("nk_")])
def test_neurokit_methods(method):
    pytest.importorskip("neurokit2")
    rows = pp.extract_features(pulse(80), FS, method=method)
    assert all(abs(r["hr"] - 80) < 2 for r in rows)


def test_unknown_method():
    with pytest.raises(ValueError):
        pp.extract_features(pulse(80), FS, method="other")


def test_scale_does_not_matter():
    big, small = (pp.extract_features(pulse(80, scale=s), FS) for s in (1, 0.001))
    assert [r["hr"] for r in big] == pytest.approx([r["hr"] for r in small])


def test_large_artifact():
    x = pulse(80)
    x[3000:3062] += 10
    hr = np.array([r["hr"] for r in pp.extract_features(x, FS)])
    assert np.isfinite(hr).mean() > 0.8
    assert np.nanmax(np.abs(hr - 80)) < 3


def test_noise_is_mostly_rejected():
    rng = np.random.default_rng(0)
    hr = [r["hr"] for _ in range(20) for r in pp.extract_features(rng.normal(size=7500), FS)]
    assert np.isnan(hr).mean() > 0.7


def test_invalid_signals():
    gap = pulse(80)
    gap[10] = np.nan
    assert pp.extract_features(gap, FS) is None
    assert pp.extract_features(np.ones(7500), FS) is None


def test_split_windows():
    assert pp.split_windows(np.arange(20000), FS).shape == (2, 7500)
