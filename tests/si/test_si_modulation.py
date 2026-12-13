"""NRZ, PAM3 and PAM4: the symbol rate, the symbols, the eyes and COM."""

from __future__ import annotations

import math

import numpy as np
import pytest

from faradeye.schematic import model as M
from faradeye.schematic.build import build
from faradeye.schematic.run import solve
from faradeye.si import eye as eyes
from faradeye.si.model import Channel, channel_from_dict
from faradeye.si.protocols import PROTOCOLS

UI = 1 / 32e9


def _pulse(tau_ui: float, spui: int = 32) -> eyes.Pulse:
    """A first-order channel's pulse: tau_ui → 0 is ISI free."""
    t = np.arange(0, 80 * UI, UI / 256)
    return eyes.pulse_from_step(t, 1 - np.exp(-t / (tau_ui * UI)), UI, spui)


def test_the_ui_is_a_symbol():
    for key, (levels, baud) in {"pcie5": (2, 32e9), "pcie6": (4, 32e9),
                                "usb4g4": (3, 25.6e9), "50gkr": (4, 26.5625e9),
                                "100gkr1": (4, 53.125e9), "gddr6x_dq": (4, 10.5e9)}.items():
        p = PROTOCOLS[key]
        assert p.levels == levels and p.baud == pytest.approx(baud)
        assert p.nyquist_hz == pytest.approx(baud / 2)
    # Every NRZ interface keeps its UI.
    for p in PROTOCOLS.values():
        if p.modulation == "nrz":
            assert p.ui_s == pytest.approx(1 / p.rate_bps)


def test_a_channel_may_set_its_own_modulation():
    ch = Channel("a", "A", protocol="pcie6")
    assert (ch.mod(), ch.levels(), ch.baud()) == ("pam4", 4, 32e9)
    ch = channel_from_dict({"name": "a", "net": "A", "protocol": "pcie5",
                            "modulation": "pam4"})
    assert ch.baud() == pytest.approx(16e9) and ch.levels() == 4
    # Older files, and unknown modulations: the interface's.
    assert channel_from_dict({"name": "a", "net": "A", "protocol": "pcie5"}).mod() == "nrz"
    assert channel_from_dict({"name": "a", "net": "A", "modulation": "qam"}).modulation is None


def test_symbols():
    assert list(eyes.symbols([0, 0, 0, 1, 1, 1, 1, 0], 4) * 3) == [0, 1, 2, 3]   # Gray
    s3 = eyes.symbols([0, 0, 0, 1, 1, 1], 3) * 2
    assert list(s3) == [0, 0, 2, 1]                                              # 0, 7
    bits = eyes.prbs(9, 3000)
    for m in (3, 4):
        lv, n = np.unique(eyes.symbols(bits, m), return_counts=True)
        assert len(lv) == m and n.min() > 0.05 * n.sum()


@pytest.mark.parametrize("m", [2, 3, 4])
def test_an_isi_free_eye_is_a_level_step_high(m):
    e = eyes.statistical_eye(_pulse(0.02), 1e-12, n_levels=m)
    assert e.height_v == pytest.approx(1 / (m - 1), rel=0.03)
    assert len(e.sub_eyes) == (0 if m == 2 else m - 1)
    # The eyes are stacked: each one's threshold a level step over the one below.
    thr = [s.threshold_v for s in e.sub_eyes]
    assert np.allclose(np.diff(thr), 1 / (m - 1), rtol=0.05) if thr else True


def test_isi_closes_pam4_sooner():
    p = _pulse(0.4)
    nrz = eyes.statistical_eye(p, 1e-12, 0.01, 0.05, 0.002)
    pam4 = eyes.statistical_eye(p, 1e-12, 0.01, 0.05, 0.002, n_levels=4)
    assert pam4.height_v < nrz.height_v / 3
    assert pam4.width_ui < nrz.width_ui
    assert pam4.height_v == min(s.height_v for s in pam4.sub_eyes)


def test_pam4_com_is_9_5_db_under_nrz_with_noise_alone():
    p = _pulse(0.02)
    nrz = eyes.com(p, 1e-12, 0, 0, 0.01)[0]
    pam4 = eyes.com(p, 1e-12, 0, 0, 0.01, n_levels=4)[0]
    assert nrz - pam4 == pytest.approx(20 * math.log10(3), abs=0.2)


def test_a_pam4_waveform_eye_has_three_eyes():
    p = _pulse(0.05)
    sy = eyes.symbols(eyes.prbs(9, 2000), 4)
    up = np.zeros(len(sy) * p.spui)
    up[::p.spui] = sy
    n = len(up) + len(p.v) - 1
    wv = np.fft.irfft(np.fft.rfft(up, n) * np.fft.rfft(p.v, n), n)[:len(up)]
    w = eyes.waveform_eye(np.arange(len(wv)) * UI / p.spui, wv, UI, n_levels=4)
    assert len(w.sub_eyes) == 3
    assert w.height_v == pytest.approx(1 / 3, rel=0.05) and w.width_ui > 0.7


def test_a_pcie_gen6_link_solves_as_pam4():
    s = M.example()
    c = s.channels[0]
    c.protocol = "pcie6"
    r = solve(build(s))[c.name]
    assert r.channel.levels() == 4
    assert r.nyquist_hz == pytest.approx(16e9)
    for e in (r.eye, r.eye_raw, r.eye_wave):
        assert e.n_levels == 4 and len(e.sub_eyes) == 3
    assert any("PAM4 eyes" in f.text for f in r.checks if f.check == "eye")
    assert r.com_db is not None


def test_the_eye_plot_draws_every_pam_eye():
    pytest.importorskip("matplotlib")
    from matplotlib.figure import Figure
    from faradeye.si.eyeplot import draw_eye
    e = eyes.statistical_eye(_pulse(0.3), 1e-12, 0.01, 0.05, 0.002, n_levels=4)
    fig = Figure()
    draw_eye(fig, e, (0.05, 0.2))
    target = [ln for ln in fig.axes[0].lines if ln.get_linewidth() == 1.8]
    assert len(target) == 3                              # the target BER's, one an eye
