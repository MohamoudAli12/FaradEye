"""A channel's equaliser: its stages on or off, auto-tuned or set by hand, on a board and
a schematic."""

from __future__ import annotations

import json

import numpy as np
import pytest

from faradeye.schematic import model as M
from faradeye.schematic.build import build
from faradeye.schematic.run import solve
from faradeye.si import eye as eyes
from faradeye.si.model import (Channel, active_eq_stages, channel_from_dict, eq_fields,
                              protocol_eq_stages)

LINK = "PCIe Gen 3 link"


def test_older_setups_keep_their_equaliser_choice():
    assert channel_from_dict({"name": "a", "net": "A", "equalize": False}).eq_stages == ()
    assert channel_from_dict({"name": "a", "net": "A", "eq_mode": "off"}).eq_stages == ()
    ch = channel_from_dict({"name": "a", "net": "A"})
    assert ch.eq_mode == "auto" and ch.eq_stages == ("ffe", "ctle", "dfe")
    ch = channel_from_dict({"name": "a", "net": "A", "eq_mode": "manual",
                            "eq_ffe": [-0.1, 0.75, -0.15], "eq_ctle_db": -6,
                            "eq_dfe_taps": 2})
    assert (ch.eq_ffe, ch.eq_ctle_db, ch.eq_dfe_taps) == ((-0.1, 0.75, -0.15), -6.0, 2)


def test_a_manual_equaliser_takes_the_largest_tap_as_main():
    eq = eyes.make_equalizer((-0.1, 0.75, -0.15), -9, 1)
    assert eq.ffe_main == 1 and eq.ctle_db == -9.0 and eq.dfe_taps == 1
    assert eyes.make_equalizer().describe() == "none"


def test_schematic_files_keep_the_equaliser():
    s = M.example()
    c = s.channels[0]
    c.eq_mode, c.eq_ffe, c.eq_ctle_db, c.eq_dfe_taps = "manual", (-0.1, 0.9), -4.0, 1
    c.eq_stages = ("ctle", "dfe")
    want = {"eq_mode": "manual", "eq_stages": ("ctle", "dfe"), "eq_ffe": (-0.1, 0.9),
            "eq_ctle_db": -4.0, "eq_dfe_taps": 1}
    back = M.Schematic.from_dict(json.loads(json.dumps(s.to_dict()))).channels[0]
    assert eq_fields(back) == want
    assert eq_fields(build(s).setup.si_channels[0]) == want


def test_only_the_stages_the_interface_defines_count():
    ch = Channel("a", "A", protocol="pcie2")        # presets and a CTLE, no DFE
    assert protocol_eq_stages(ch.proto()) == ("ffe", "ctle")
    assert active_eq_stages(ch, ch.proto()) == ("ffe", "ctle")
    ch.eq_stages = ("dfe",)
    assert active_eq_stages(ch, ch.proto()) == ()


@pytest.fixture(scope="module")
def solved():
    out = {}
    for key, mode, stages in (("auto", "auto", ("ffe", "ctle", "dfe")),
                              ("manual", "manual", ("ffe", "ctle", "dfe")),
                              ("off", "auto", ()), ("dfe", "auto", ("dfe",))):
        s = M.example()
        c = s.channels[0]
        c.eq_mode, c.eq_stages = mode, stages
        c.eq_ffe, c.eq_ctle_db, c.eq_dfe_taps = (0.8, -0.2), -6.0, 1
        out[key] = solve(build(s))[LINK]
    return out


def test_every_mode_has_raw_and_equalised_prbs_eyes(solved):
    for r in solved.values():
        assert r.eye_wave is not None and r.eye_wave_raw is not None
        assert r.eye_wave_raw.eq.describe() == "none"
    # The raw eyes are the channel's alone, whatever the equaliser.
    raw = [r.eye_wave_raw.height_v for r in solved.values()]
    assert np.allclose(raw, raw[0])


def test_the_manual_equaliser_is_the_one_solved(solved):
    r = solved["manual"]
    for e in (r.eye, r.eye_wave):
        assert e.eq.ffe == (0.8, -0.2) and e.eq.ctle_db == -6.0 and e.eq.dfe_taps == 1
    assert solved["off"].eye.eq.describe() == "none"
    assert solved["off"].eye_wave.height_v == pytest.approx(solved["off"].eye_wave_raw.height_v)
    assert solved["auto"].eye.eq.describe() != "none"       # PCIe Gen 3 has a DFE at least


def test_auto_tunes_only_the_stages_switched_on(solved):
    eq = solved["dfe"].eye.eq
    assert eq.dfe_taps > 0 and eq.ctle_db == 0.0 and eq.ffe == (1.0,)


def test_plot_shows_the_raw_prbs_eye():
    pytest.importorskip("qtpy")
    from qtpy.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from faradeye.si.gui.plot import SIPlot

    class R:
        eye = eye_raw = object()
        eye_wave, eye_wave_raw = object(), object()

    p = SIPlot()
    p.chk_wave.setChecked(True)
    p.chk_eq.setChecked(False)
    assert p._pick_eye(R) is R.eye_wave_raw
    p.chk_eq.setChecked(True)
    assert p._pick_eye(R) is R.eye_wave


def test_equaliser_box_edits_a_channel():
    pytest.importorskip("qtpy")
    from qtpy.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from faradeye.si.gui.eq_box import EqualizerBox, describe, parse_taps

    assert parse_taps("−0.1, 0.75 -0.15") == (-0.1, 0.75, -0.15)
    assert parse_taps("") == () and parse_taps("x") is None and parse_taps("0, 0") is None
    ch = Channel("a", "A", protocol="pcie3")
    box = EqualizerBox()
    box.load(ch, ch.proto())
    box.cmb_mode.setCurrentIndex(box.cmb_mode.findData("manual"))
    assert ch.eq_dfe_taps == ch.proto().dfe_taps            # starts at the interface's
    box._preset(2)
    box.spin_ctle.setValue(-7.5)
    box.spin_dfe.setValue(2)
    assert ch.eq_mode == "manual" and ch.eq_ffe == tuple(round(c, 3) for c in
                                                          ch.proto().ffe_presets[1])
    assert (ch.eq_ctle_db, ch.eq_dfe_taps) == (-7.5, 2)
    box.chk_stage["ffe"].setChecked(False)
    assert ch.eq_stages == ("ctle", "dfe")
    assert describe(ch, ch.proto()) == "CTLE -7.5 dB, DFE 2 taps"


def test_equaliser_box_greys_stages_the_interface_lacks():
    pytest.importorskip("qtpy")
    from qtpy.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from faradeye.si.gui.eq_box import EqualizerBox

    ch = Channel("a", "A", protocol="pcie2")
    box = EqualizerBox()
    box.load(ch, ch.proto())
    assert not box.chk_stage["dfe"].isEnabled() and box.chk_stage["ctle"].isEnabled()
    assert box.stages_on() == ("ffe", "ctle")
    from faradeye.si.gui.eq_box import describe
    assert describe(ch, ch.proto()) == "auto: FFE + CTLE"
