"""The Signal Integrity part of the user's setup: channels and settings.

A **channel** is a net (or a differential pair), followed through any series parts (an
AC-coupling capacitor, a series resistor) to the nets beyond, from a driving part to a
receiving one. It names its interface (:mod:`faradeye.si.protocols`), which sets the rate,
swing, edges, terminations, equaliser and limits, any of which it can override, and the
buffers at each end: generic ones (a supply, an output resistance, an edge, a pad
capacitance) or IBIS models. Aggressor nets add their crosstalk.

These live in the same setup file as the rest of FaradEye's setup. Nothing here imports the
DC model, so the setup can import this module.
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from faradeye.core.model.spice import SpiceRef
from faradeye.si.protocols import (MODULATIONS, PROTOCOLS, Protocol, bits_per_symbol,
                                  mod_levels, protocol)

ROUGHNESS_MODELS = (("smooth", "Smooth"), ("hammerstad", "Hammerstad (RMS)"),
                    ("groisse", "Groisse (RMS)"), ("huray", "Huray (snowball)"))
CORNERS = (("typ", "Typical"), ("min", "Slow (min)"), ("max", "Fast (max)"))
#: How a channel's equaliser stages get their values: tuned for the most open eye over the
#: interface's presets and gains (auto), or the user's (manual).
EQ_MODES = (("auto", "Auto-tuned (best for the interface)"), ("manual", "Set values myself"))
#: A channel's equaliser stages, each switched on or off; one its interface does not define
#: is left out (see :func:`active_eq_stages`).
EQ_STAGES = (("ffe", "TX FFE"), ("ctle", "RX CTLE"), ("dfe", "RX DFE"))
#: The fields that hold a channel's equaliser, a board's or a schematic's.
EQ_FIELDS = ("eq_mode", "eq_stages", "eq_ffe", "eq_ctle_db", "eq_dfe_taps")
#: The fields that hold a channel's jitter, a board's or a schematic's, in UI (see
#: :func:`jitter_of`).
JITTER_FIELDS = ("tx_rj_ui", "tx_dj_ui", "dcd_ui", "rx_rj_ui", "rx_dj_ui")


@dataclass
class Buffer:
    """A channel end's buffer: ``generic`` (from the values here) or ``ibis`` (a model
    in an IBIS file, at a corner)."""
    kind: str = "generic"
    vcc_v: float = 3.3
    r_out_ohm: float = 33.0
    edge_s: float = 0.5e-9               # 0–100 % of a generic edge
    c_pf: float = 2.0
    ibis_file: str = ""
    ibis_model: str = ""
    ibis_pin: str = ""                   # for its package parasitics; "" the [Package]'s
    corner: str = "typ"


#: A buffer's fields that say which IBIS model it is.
IBIS_FIELDS = ("ibis_file", "ibis_model", "ibis_pin", "corner")


#: A termination this high or more is none: the receiver is left open.
OPEN_OHM = 1e5


@dataclass
class PartModel:
    """A lumped part's own model, in place of the engine's defaults: a capacitor's ESR and
    ESL, an inductor's ESR, a resistor's ESL (None: the default), or a SPICE subcircuit
    whose impedance between its first two pins is taken at every frequency (when its
    ``use`` is on; then the part's value, ESR and ESL are not used)."""
    esr_ohm: Optional[float] = None
    esl_h: Optional[float] = None
    spice: Optional[SpiceRef] = None


def part_model_from_dict(d) -> PartModel:
    d = d or {}
    num = (lambda v: None if v is None else float(v))
    return PartModel(num(d.get("esr_ohm")), num(d.get("esl_h")),
                     SpiceRef.from_dict(d.get("spice")))


@dataclass
class Channel:
    name: str
    net: str                             # the first net (a pair's positive leg)
    partner: str = ""                    # a pair's negative leg; "" single-ended
    protocol: str = "custom"
    driver_ref: str = ""                 # "" guessed: one end of the net
    receiver_ref: str = ""
    driver: Buffer = field(default_factory=Buffer)
    receiver: Buffer = field(default_factory=Buffer)
    # Overrides of the protocol's values (None: the protocol's).
    rate_bps: Optional[float] = None
    swing_v: Optional[float] = None
    rise_s: Optional[float] = None
    r_source_ohm: Optional[float] = None
    r_term_ohm: Optional[float] = None
    v_term_v: float = 0.0
    series_r_ohm: float = 0.0            # at the driver
    il_max_db: Optional[float] = None
    rl_max_db: Optional[float] = None
    eye_h_v: Optional[float] = None
    eye_w_ui: Optional[float] = None
    aggressors: List[str] = field(default_factory=list)
    follow_series: bool = True
    not_fitted: List[str] = field(default_factory=list)   # parts left off (a variant's)
    ticked: bool = False                 # in the Channels list: solved by Solve
    prbs: int = 7
    # The modulation, a key of MODULATIONS ("nrz", "pam3", "pam4"); None: the interface's.
    modulation: Optional[str] = None
    use_ibis_eye: bool = False           # eye from the IBIS transient, not the linear model
    # The equaliser: its stages switched on (keys of EQ_STAGES), and their values "auto"
    # (the interface's presets and CTLE gains, the most open eye) or "manual" (below).
    eq_mode: str = "auto"
    eq_stages: Tuple[str, ...] = ("ffe", "ctle", "dfe")
    eq_ffe: Tuple[float, ...] = ()       # manual TX FFE taps (the main one the largest); () none
    eq_ctle_db: float = 0.0              # manual CTLE DC gain, dB (≤ 0: peaking of −eq_ctle_db)
    eq_dfe_taps: int = 0                 # manual DFE taps
    # The impedance the TDR is referred to, Ω; None: the interface's (see tdr_ref).
    tdr_ref_ohm: Optional[float] = None
    # Its jitter, UI: random (rms) and deterministic (peak to peak) at each end, and the
    # transmitter's duty-cycle distortion (peak to peak). None: the interface's figure,
    # which counts as the transmitter's; the interfaces give none for the others.
    tx_rj_ui: Optional[float] = None
    tx_dj_ui: Optional[float] = None
    dcd_ui: Optional[float] = None
    rx_rj_ui: Optional[float] = None
    rx_dj_ui: Optional[float] = None
    # Its parts' own models (ESR, ESL, SPICE), by reference; a part not here takes the
    # engine's defaults.
    part_models: Dict[str, PartModel] = field(default_factory=dict)

    def __post_init__(self):
        self.name = self.name or (f"{self.net}/{self.partner}" if self.partner else self.net)

    @property
    def is_pair(self) -> bool:
        return bool(self.partner)

    def proto(self) -> Protocol:
        return protocol(self.protocol)

    def z_target(self) -> float:
        """The impedance the channel is judged against: the interface's target (Zdiff for
        a differential interface, Z0 for a single-ended one); a custom channel's is 100 Ω
        for a pair, 50 Ω for a single net."""
        if self.protocol == "custom":
            return 100.0 if self.is_pair else 50.0
        return float(self.proto().z_target_ohm)

    def rx_term(self) -> Optional[float]:
        """The receiver's termination, Ω, or None: unterminated (open), as a termination
        of :data:`OPEN_OHM` or more is taken."""
        rt = self.value("r_term_ohm")
        return float(rt) if rt is not None and rt < OPEN_OHM else None

    def tdr_ref(self) -> float:
        """The impedance the TDR is referred to: the override, else :meth:`z_target`."""
        if self.tdr_ref_ohm:
            return float(self.tdr_ref_ohm)
        return self.z_target()

    def value(self, key: str):
        own = getattr(self, key, None)
        return own if own is not None else getattr(self.proto(), key)

    def mod(self) -> str:
        """The modulation the channel runs: its own, else the interface's."""
        m = self.value("modulation")
        return m if m in MODULATIONS else "nrz"

    def levels(self) -> int:
        return mod_levels(self.mod())

    def baud(self) -> float:
        """Symbols a second: the bit rate over the modulation's bits a symbol."""
        return float(self.value("rate_bps")) / bits_per_symbol(self.mod())

    def jitter(self) -> "Jitter":
        return jitter_of(self, self.proto(), self.baud())

    def ui_s(self) -> float:
        """The unit interval: one symbol."""
        return 1.0 / self.baud()


@dataclass
class SISettings:
    # Cross-sections
    segment_mm: float = 1.0
    window_mm: float = 1.5
    etch_mm: float = 0.0                 # a trace's top narrower by this on each side
    roughness: str = "huray"
    rq_um: float = 1.0
    huray_radius_um: float = 0.5
    huray_sr: float = 1.5
    via_models: bool = True
    # The build solved: a KiCad 10 assembly variant's name, or "" for the board's own DNP.
    variant: str = ""
    # Sweep
    f_max_hz: Optional[float] = None     # None: from the rate (at least 5 × Nyquist)
    df_hz: float = 20e6
    # The TDR plot's time axis, round trip, s; None: the line and its far end (2.5 × the
    # delay and 4 edges). At most the record's 1/df.
    tdr_span_s: Optional[float] = None
    # Quick Scan
    scan_segment_mm: float = 2.0
    z_target_ohm: float = 50.0
    z_tol_pct: float = 10.0
    diff_target_ohm: Optional[float] = None
    kb_limit: float = 0.03
    scan_f_max_hz: float = 10e9
    skew_limit_mm: float = 0.15
    stitch_radius_mm: float = 2.0
    scan_nets: str = "all"               # "all" signals, or "scope": the nets ticked
    scan_slow: bool = False              # "all" also takes the slow control nets
    report_format: str = "html"
    # The 3D view: the Quick Scan's and a solved channel's impedance along the traces, the
    # channel's TX and RX.
    scan_3d: bool = True
    result_3d: bool = True
    end_labels_3d: bool = True
    # Nets the user set, over their names: [positive, negative] pairs, single-ended nets.
    manual_pairs: List[List[str]] = field(default_factory=list)
    manual_single: List[str] = field(default_factory=list)


def buffer_from_dict(d: Optional[dict]) -> Buffer:
    known = {f.name for f in dataclasses.fields(Buffer)}
    return Buffer(**{k: v for k, v in (d or {}).items() if k in known})


def channel_from_dict(d: dict) -> Channel:
    known = {f.name for f in dataclasses.fields(Channel)} - {"driver", "receiver"}
    kw = {k: v for k, v in d.items() if k in known}
    kw["aggressors"] = [str(x) for x in d.get("aggressors", [])]
    kw["not_fitted"] = [str(x) for x in d.get("not_fitted", [])]
    kw["part_models"] = {str(k): part_model_from_dict(v)
                         for k, v in (d.get("part_models") or {}).items()}
    if kw.get("protocol") not in PROTOCOLS:
        kw["protocol"] = "custom"
    if kw.get("modulation") not in MODULATIONS:
        kw["modulation"] = None
    kw.update(eq_from_dict(d))
    return Channel(driver=buffer_from_dict(d.get("driver")),
                   receiver=buffer_from_dict(d.get("receiver")), **kw)


def eq_from_dict(d: dict) -> dict:
    """A channel's equaliser fields from its saved dict, a setup's or a schematic's: an
    older file's mode "off" (or ``equalize: false``) is every stage off."""
    keys = [k for k, _ in EQ_STAGES]
    mode = d.get("eq_mode")
    off = mode == "off" or (mode is None and not d.get("equalize", True))
    stages = d.get("eq_stages")
    stages = keys if stages is None else [k for k in keys if k in stages]
    return {"eq_mode": mode if mode in {k for k, _ in EQ_MODES} else "auto",
            "eq_stages": () if off else tuple(stages),
            "eq_ffe": tuple(float(c) for c in d.get("eq_ffe") or ()),
            "eq_ctle_db": min(float(d.get("eq_ctle_db") or 0.0), 0.0),
            "eq_dfe_taps": max(int(d.get("eq_dfe_taps") or 0), 0)}


def eq_fields(obj) -> dict:
    """``obj``'s equaliser fields (EQ_FIELDS), to copy to another channel or compare."""
    return {k: tuple(getattr(obj, k)) if k in ("eq_stages", "eq_ffe") else getattr(obj, k)
            for k in EQ_FIELDS}


@dataclass(frozen=True)
class Jitter:
    """A channel's jitter in all, UI: random (rms), deterministic and duty-cycle distortion
    (both peak to peak)."""
    rj: float = 0.0
    dj: float = 0.0
    dcd: float = 0.0

    def describe(self) -> str:
        return (f"RJ {self.rj:.3g} UI rms, DJ {self.dj:.3g} UI"
                + (f", DCD {self.dcd:.3g} UI" if self.dcd else ""))


def jitter_fields(obj) -> dict:
    """``obj``'s jitter fields (JITTER_FIELDS), to copy to another channel or compare."""
    return {k: getattr(obj, k) for k in JITTER_FIELDS}


def jitter_of(obj, p: Protocol, baud: Optional[float] = None) -> Jitter:
    """``obj``'s jitter on interface ``p`` at ``baud`` (None: the interface's): its own
    values over the interface's. The ends' random jitter adds as the root of the sum of
    squares (independent sources), their deterministic jitter adds up (the worst case)."""
    own = jitter_fields(obj)
    rj, dj = p.jitter_ui(baud)
    tx_rj = rj if own["tx_rj_ui"] is None else own["tx_rj_ui"]
    tx_dj = dj if own["tx_dj_ui"] is None else own["tx_dj_ui"]
    return Jitter(math.hypot(tx_rj, own["rx_rj_ui"] or 0.0), tx_dj + (own["rx_dj_ui"] or 0.0),
                  own["dcd_ui"] or 0.0)


def protocol_eq_stages(p: Protocol) -> Tuple[str, ...]:
    """The equaliser stages interface ``p`` defines: TX FFE presets to choose from, a CTLE
    gain range, DFE taps."""
    has = {"ffe": len(p.ffe_presets) > 1, "ctle": tuple(p.ctle_range_db) != (0.0, 0.0),
           "dfe": p.dfe_taps > 0}
    return tuple(k for k, _ in EQ_STAGES if has[k])


def active_eq_stages(obj, p: Protocol) -> Tuple[str, ...]:
    """The stages of ``obj``'s equaliser that are switched on and that ``p`` defines."""
    on = getattr(obj, "eq_stages", tuple(k for k, _ in EQ_STAGES))
    return tuple(k for k in protocol_eq_stages(p) if k in on)


def settings_from_dict(d: Optional[dict]) -> SISettings:
    known = {f.name for f in dataclasses.fields(SISettings)}
    return SISettings(**{k: v for k, v in (d or {}).items() if k in known})


def new_channel(net: str, partner: str = "", protocol: Optional[str] = None) -> Channel:
    """A channel for ``net`` (and ``partner``), its interface guessed from the name."""
    from faradeye.si.pairs import by_name, diff_target
    if protocol is None:
        guesses = (("usb4", "usb4g3"), ("tbt", "usb4g3"), ("thunderbolt", "usb4g3"),
                   ("usb", "usb2"), ("pcie", "pcie3"), ("sata", "sata3"), ("hdmi", "hdmi20"),
                   ("tmds", "hdmi20"), ("lvds", "lvds"), ("mipi", "mipi_dphy"),
                   ("csi", "mipi_dphy"), ("dsi", "mipi_dphy"), ("sgmii", "sgmii"),
                   ("dq", "ddr4_dq"))
        protocol = by_name(net, guesses, "pcie3") or ("lvds" if partner else "cmos")
    ch = Channel("", net, partner, protocol)
    if partner and protocol == "custom":
        ch.r_term_ohm = diff_target(net) / 2
    match_generic(ch)
    return ch


def not_fitted(snap, s: SISettings, ch: Channel) -> List[str]:
    """The parts ``ch`` does not go through: the board's DNP in the build ``s`` solves (a
    variant the board does not have: its own DNP) and the channel's own list."""
    variant = s.variant if s.variant in getattr(snap, "variants", {}) else ""
    board = snap.dnp_refs(variant) if snap is not None else []
    return sorted(set(board) | set(ch.not_fitted))


def match_generic(ch: Channel):
    """Set ``ch``'s generic buffers to its interface: the driver's output resistance,
    edge and supply give the interface's swing into its termination (a pair's legs
    each swing half of it), and both ends' capacitance is the interface's pad's (a
    SerDes pad's half a picofarad, not a CMOS pin's few)."""
    p = ch.proto()
    rs, rt = ch.value("r_source_ohm"), ch.value("r_term_ohm")
    d = ch.driver
    d.r_out_ohm = rs
    from faradeye.si.ibis import edge_from_rise
    d.edge_s = edge_from_rise(ch.value("rise_s"))
    if ch.partner and rt < 1e5:
        d.vcc_v = round(0.5 * ch.value("swing_v") * (rs + rt) / rt, 3)
    elif not ch.partner:
        d.vcc_v = ch.value("swing_v")
    ch.receiver.vcc_v = d.vcc_v
    d.c_pf = ch.receiver.c_pf = p.c_rx_f * 1e12
