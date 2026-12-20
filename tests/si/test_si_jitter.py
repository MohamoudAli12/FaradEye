"""A channel's own jitter: each end's over the interface's, duty-cycle distortion through
the channel, and the box that sets it on a board and in a schematic."""

import json

import numpy as np
import pytest

from faradeye.schematic import model as M
from faradeye.schematic.build import build
from faradeye.schematic.run import solve
from faradeye.si import eye as eyes
from faradeye.si.model import Channel, channel_from_dict, jitter_fields

SPUI = 32


def _pulse(tau_ui=0.0, n=40):
    """A 1 UI pulse, through a one-pole low-pass of time constant ``tau_ui`` if given."""
    t = np.arange(n * SPUI) / SPUI
    if tau_ui:
        def step(x):
            return np.where(x > 0, 1 - np.exp(-np.maximum(x, 0) / tau_ui), 0.0)
    else:
        def step(x):
            return (x >= 0).astype(float)
    return eyes.Pulse(t * 1e-10, step(t - 4) - step(t - 5), 1e-10, SPUI)


def test_a_channels_jitter_is_the_interfaces_until_set():
    ch = Channel("a", "A", protocol="pcie3")
    assert (ch.jitter().rj, ch.jitter().dj, ch.jitter().dcd) == (0.01, 0.05, 0.0)
    ch.rx_rj_ui, ch.rx_dj_ui, ch.dcd_ui = 0.0075, 0.02, 0.03
    j = ch.jitter()
    assert j.rj == pytest.approx(0.0125) and j.dj == pytest.approx(0.07) and j.dcd == 0.03
    ch.tx_rj_ui = ch.tx_dj_ui = 0.0                  # 0 is a value, not the interface's
    assert (ch.jitter().rj, ch.jitter().dj) == (0.0075, 0.02)
    slow = Channel("b", "B", protocol="cmos", rate_bps=200e6)
    assert slow.jitter().dj == pytest.approx(50e-12 * 200e6)      # given in seconds


def test_duty_cycle_distortion_narrows_a_clean_eye_by_itself():
    p = _pulse()
    e = eyes.statistical_eye(p, 1e-12, phases_per_ui=None, dcd=eyes.dcd_pulses(p, 0.25))
    assert e.width_ui == pytest.approx(0.75, abs=0.07)
    assert e.height_v == pytest.approx(1.0, rel=0.02)


@pytest.mark.parametrize("ffe", [(1.0,), (-0.1, 0.7, -0.2)])
def test_dcd_pulses_are_the_waveform_with_its_edges_moved(ffe):
    """The two pulses, superposed, are the waveform of symbols sent with alternate edges
    late and early, through the FFE."""
    tau, d = 0.4, 0.125
    eq = eyes.make_equalizer(ffe)
    even, odd = eyes.dcd_pulses(_pulse(tau), d, eq)
    bits = eyes.prbs(7, 24).astype(float)
    n = 34 * SPUI
    got = np.zeros(n)
    for k, b in enumerate(bits):
        v = (even, odd)[k % 2].v[:n - k * SPUI]
        got[k * SPUI:] += b * v
    sent = np.zeros(len(bits) + len(ffe))             # the FFE's output level each symbol
    for k, b in enumerate(bits):
        for j, c in enumerate(ffe):
            sent[k + j] += c * b
    t = np.arange(n) / SPUI
    want, last = np.zeros(n), 0.0
    for i, y in enumerate([*sent, 0.0]):
        k = i - eq.ffe_main                           # the symbol slot
        x = t - 4 - k - (d / 2 if k % 2 == 0 else -d / 2)
        want += (y - last) * np.where(x > 0, 1 - np.exp(-np.maximum(x, 0) / tau), 0)
        last = y
    assert np.abs(got - want).max() < 0.02


def test_a_lossy_channel_amplifies_duty_cycle_distortion():
    def lost(tau):
        p = _pulse(tau)
        clean = eyes.statistical_eye(p, 1e-12, phases_per_ui=128)
        dcd = eyes.statistical_eye(p, 1e-12, phases_per_ui=128, dcd=eyes.dcd_pulses(p, 0.1))
        return clean.width_ui - dcd.width_ui
    assert lost(0.8) > 1.2 * lost(0.1) > 0.1


def test_com_falls_with_duty_cycle_distortion():
    p = _pulse(0.5)
    assert eyes.com(p, 1e-12, 0, 0, 1e-3, dcd=eyes.dcd_pulses(p, 0.1))[0] < \
        eyes.com(p, 1e-12, 0, 0, 1e-3)[0] - 0.3
    assert eyes.com(p, 1e-12, 0, 0, 1e-3, dcd=eyes.dcd_pulses(p, 0.0))[0] == \
        pytest.approx(eyes.com(p, 1e-12, 0, 0, 1e-3)[0], abs=0.01)


def test_a_schematics_jitter_is_saved_and_reaches_the_eye():
    s = M.example()
    base = solve(build(s))["PCIe Gen 3 link"]
    want = {"tx_rj_ui": 0.015, "tx_dj_ui": 0.08, "dcd_ui": 0.04, "rx_rj_ui": 0.01,
            "rx_dj_ui": None}
    for k, v in want.items():
        setattr(s.channels[0], k, v)
    s = M.Schematic.from_dict(json.loads(json.dumps(s.to_dict())))
    b = build(s)
    ch = b.setup.si_channels[0]
    assert jitter_fields(ch) == want
    assert jitter_fields(channel_from_dict(b.setup.to_dict()["si_channels"][0])) == want
    r = solve(b)[ch.name]
    assert r.eye.width_ui < base.eye.width_ui - 0.1
    assert r.com_db < base.com_db


def test_the_jitter_box_tells_zero_from_not_set():
    pytest.importorskip("qtpy")
    from qtpy.QtWidgets import QApplication
    _app = QApplication.instance() or QApplication([])
    from faradeye.si.gui.jitter_box import JitterBox
    ch = Channel("a", "A", protocol="pcie3", rx_dj_ui=0.02)
    box = JitterBox()
    box.load(ch, ch.proto(), ch.baud())
    assert box.spins["tx_rj_ui"].text() == "interface's"
    assert box.spins["dcd_ui"].text() == "none"
    assert box.spins["rx_dj_ui"].value() == 0.02
    box.spins["tx_rj_ui"].setValue(0.0)
    assert ch.tx_rj_ui == 0.0 and ch.tx_dj_ui is None and ch.rx_dj_ui == 0.02
    assert "RJ 0 UI rms, DJ 0.07 UI" in box.lbl.text()
    box.spins["tx_rj_ui"].setValue(box.spins["tx_rj_ui"].minimum())
    assert ch.tx_rj_ui is None
