"""Recompute the V1 axion benchmark from the relation stated in preprint v2.

m_a = 5.70 micro-eV * (1e12 GeV / f_a), with f_a = M* = 1.59e10 GeV (row V1 of
the vacuum table). The QCD coefficient 5.70 is the external input the manuscript
cites; its uncertainty is not propagated here.
"""

import json

COEFFICIENT_MICRO_EV = 5.70
F_A_GEV = 1.59e10  # M* of the fixed reference vacuum V1

m_a = COEFFICIENT_MICRO_EV * 1e12 / F_A_GEV
with open("result.json", "w", encoding="utf-8") as f:
    json.dump({"m_a_micro_eV": m_a}, f)
print(f"m_a = {m_a:.2f} micro-eV")
