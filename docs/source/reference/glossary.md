(glossary)=
# Glossary

Terms as FaradEye uses them. Where a term has a page of its own, it links there.

## Power integrity

Anti-resonance
: An impedance peak where one capacitor bank's inductance resonates with the next bank's
  capacitance.

Boost
: A pin *above* its VRM's regulated voltage, as happens upstream of a remote sense point.
  Judged against the tolerance like a drop.

Control loop bandwidth
: The frequency up to which a regulator's feedback loop holds its output. Below it the AC
  result is not the rail's real impedance, so targets are judged only above it.

Drop (IR drop)
: Voltage lost to current through copper resistance: a pin *below* its VRM's regulated
  voltage.

ESR, ESL, DCR
: A part's equivalent series resistance and inductance; a series part's DC resistance.

Hot loop
: The path a switcher's pulsed input current takes: input capacitor, switching device and
  back through ground. Its inductance sets the switch node's ringing and the magnetic
  coupling to nearby nets.

Load
: A part that draws current from a rail, judged PASS/FAIL against its tolerance.

Net group
: Nets solved together because series links join them; each is driven by at most one VRM.

PDN
: Power distribution network: everything between a regulator and the chips it feeds —
  planes, traces, vias, capacitors and the return path.

Power tree
: The setup's model of the PDN: VRMs, loads and series links. See
  {doc}`/explanation/power-tree`.

Probe
: An AC measurement point: a chip's supply and ground pins (or a die port), with a target.

Remote sense
: A VRM regulating the voltage at a point other than its output, usually at the load.

Series link
: A part that passes DC from one net to another (ferrite, fuse, sense resistor, load switch,
  0 Ω link), with its resistance.

Target impedance
: The highest PDN impedance that keeps a rail's ripple and droop within tolerance for the
  expected load steps.

Victim, aggressor
: In Coupled Noise, the signal net that picks noise up, and the switcher that makes it.

VRM
: Any regulator or supply: source, LDO, switcher or isolated converter.

## Signal integrity

BER
: Bit error ratio. The eye is measured at the interface's target BER, often 10⁻¹² (10⁻⁶ for
  PAM4 PCIe Gen 6 before FEC).

Channel
: One link from driver to receiver, solved in full: S-parameters, TDR, eye and checks.

COM
: Channel operating margin: the ratio of the signal to the noise and interference at the
  receiver, in dB; 3 dB or more passes.

CTLE, FFE, DFE
: Equaliser stages: continuous-time linear (RX), feed-forward taps (TX) and decision
  feedback (RX).

Insertion loss, return loss
: How much of the signal arrives (S21) and how much is reflected back (S11), against
  frequency.

NEXT, FEXT
: Near-end and far-end crosstalk.

Nyquist frequency
: Half the symbol rate: where loss limits are usually set.

NRZ, PAM3, PAM4
: Two, three and four signal levels per symbol.

Quick Scan
: The SI pass over every signal net: impedance, crosstalk, reference, stubs and skew per
  cross-section, no setup needed.

Stub
: The unused part of a via barrel below the layer a signal leaves on; it resonates and notches
  the insertion loss.

TDR
: Time-domain reflectometry: impedance against distance along the channel.

UI
: Unit interval: one symbol's time.

## General

Mesh
: The triangles the copper is divided into for solving. **Max edge** is the largest triangle.

PTH
: Plated through hole: a pad or via with a plated drill.

Snapshot
: A board saved by FaradEye as it read it (`.faradeye.json.gz`), openable anywhere.
