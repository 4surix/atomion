# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

from atomion import *
from atomion.utile import u

eau = Molecule('H2O')
M = masse_molaire(eau)
assert abs(M - 18.015) < 0.01

n = quantite_matiere(18.015, M)
assert abs(n - 1) < 1e-6

assert abs(concentration_massique(5.85, 0.1) - 58.5) < 1e-6
assert abs(concentration_molaire(0.1, 0.5) - 0.2) < 1e-6

# pH : acide fort, base forte, acide faible, base faible, tampon
assert abs(pH(0.01) - 2) < 1e-6
assert abs(pH(0.01, base=True) - 12) < 1e-6
assert abs(pH(0.1, pKa=4.75) - 2.88) < 0.01
assert abs(pH(0.1, pKa=9.25, base=True) - 11.13) < 0.01
assert abs(pH_tampon(4.75, 0.1, 0.1) - 4.75) < 1e-6

# Énergie nucléaire : Δm · c²
assert abs(energie_nucleaire(u) - 1.4924e-10) < 1e-13
