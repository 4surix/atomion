# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

from atomion import *

oxydoR = OxydoReduction(
    Ion('{Cr2O7 2-}'),
    Atome('Fe')
)
assert oxydoR.don == 'Fe -> Fe²⁺ + 2 e⁻'
assert oxydoR.gain == 'Cr₂O₇²⁻ + 14 H⁺ + 6 e⁻ -> 2 Cr³⁺ + 7 H₂O'
assert oxydoR.equation == '3 Fe + Cr₂O₇²⁻ + 14 H⁺ -> 3 Fe²⁺ + 2 Cr³⁺ + 7 H₂O'

# Nombres d'oxydation et roles redox

assert nombre_oxydation(Ion('{Cr2O7 2-}'), 'Cr') == 6
assert nombre_oxydation(Ion('{MnO4 -}'), 'Mn') == 7
assert nombre_oxydation(Atome('Fe'), 'Fe') == 0
assert bornes_oxydation('Mn') == (0, 7)
assert role_oxydation(Ion('{Cr2O7 2-}')) == 'oxydant'
assert role_oxydation(Atome('Fe')) == 'reducteur'

# Deduction automatique de couples absents du dictionnaire

oxydoR = OxydoReduction(Ion('{MnO4 -}'), Atome('Fe'))
assert (
    oxydoR.equation
    == '5 Fe + 2 MnO₄⁻ + 16 H⁺ -> 5 Fe²⁺ + 2 Mn²⁺ + 8 H₂O'
)

oxydoR = OxydoReduction(Ion('{MnO4 -}'), Ion('{Fe 2+}'))
assert (
    oxydoR.equation
    == '5 Fe²⁺ + MnO₄⁻ + 8 H⁺ -> 5 Fe³⁺ + Mn²⁺ + 4 H₂O'
)

oxydoR = OxydoReduction(Atome('Fe'), Ion('{Fe 3+}'))
assert oxydoR.equation == 'Fe + 2 Fe³⁺ -> 3 Fe²⁺'

oxydoR = OxydoReduction(Molecule('Cl2'), Ion('{I -}'))
assert oxydoR.equation == '2 I⁻ + Cl₂ -> I₂ + 2 Cl⁻'

# Oxydation de l'ion oxalate par le permanganate (coefficients croisés)

oxydoR = OxydoReduction(Ion('{MnO4 -}'), Ion('{C2O4 2-}'))
assert (
    oxydoR.equation
    == '5 C₂O₄²⁻ + 2 MnO₄⁻ + 16 H⁺ -> 10 CO₂ + 2 Mn²⁺ + 8 H₂O'
)
assert nombre_oxydation(Ion('{C2O4 2-}'), 'C') == 3
assert nombre_oxydation(Molecule('CO2'), 'C') == 4

# Demi-equation deduite

demi_equation = DemiEquation(Ion('{Fe 2+}'), Ion('{Fe 3+}'))
demi_equation.equilibrer()
assert demi_equation == 'Fe²⁺ -> Fe³⁺ + e⁻'

# Affichage detaille des etapes

OxydoReduction(Atome('Fe'), Ion('{Fe 3+}'), afficher=True)
