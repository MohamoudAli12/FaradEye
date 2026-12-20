"""A small IBIS file: one 50 Ω output model on pin 1."""

IBS = """\
[IBIS Ver]   5.0
[File Name]  test.ibs
[Component]  TESTCHIP
[Manufacturer] Nobody
[Package]
| typ min max
R_pkg  0.2   0.1   0.3
L_pkg  2nH   1nH   3nH
C_pkg  0.5pF 0.4pF 0.6pF
[Pin]  signal_name  model_name  R_pin  L_pin  C_pin
1      DQ0          OUT50       0.5    3n     0.7p
2      GND          GND
[Model]  OUT50
Model_type  Output
C_comp  2pF  1.8pF  2.2pF
[Voltage Range]  3.3  3.0  3.6
[Pulldown]
| V   I(typ)  I(min)  I(max)
-3.3  -66m  -60m  -72m
0     0      0      0
3.3   66m    60m    72m
6.6   132m   120m   144m
[Pullup]
-3.3  66m   60m   72m
0     0     0     0
3.3   -66m  -60m  -72m
6.6   -132m -120m -144m
[Ramp]
dV/dt_r  1.98/0.5n  1.8/0.6n  2.16/0.4n
dV/dt_f  1.98/0.5n  1.8/0.6n  2.16/0.4n
R_load = 50
[End]
"""
