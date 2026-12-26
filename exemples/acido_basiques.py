# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

from atomion import *
from atomion import couples

# Reaction avec un couple acide/base connu

reaction = AcidoBasique('{C3H5O2 -}', '{H3O +}')
assert reaction.don == 'H₃O⁺ -> H₂O + H⁺'
assert reaction.gain == 'C₃H₅O₂⁻ + H⁺ -> C₃H₆O₂'
assert reaction.equation == 'H₃O⁺ + C₃H₅O₂⁻ -> H₂O + C₃H₆O₂'
assert reaction.ambigue is False
assert reaction.equilibres_possibles == [reaction.equation]

# Deduction automatique d'un couple acide/base inconnu

reaction = AcidoBasique('{CN -}', '{H3O +}')
assert reaction.equation == 'H₃O⁺ + CN⁻ -> H₂O + HCN'
assert reaction.ambigue is False

# Acide et base neutres

reaction = AcidoBasique('HBr', 'NH3')
assert reaction.equation == 'HBr + NH₃ -> Br⁻ + NH₄⁺'

# Ampholyte et auto-protolyse de l'eau

reaction = AcidoBasique('{HCO3 -}', '{HO -}')
assert reaction.equation == 'HCO₃⁻ + HO⁻ -> CO₃²⁻ + H₂O'

reaction = AcidoBasique('H2O', 'H2O')
assert reaction.equation == 'H₂O + H₂O -> HO⁻ + H₃O⁺'
assert reaction.ambigue is False

# Plusieurs equilibres possibles pour un couple ambigu

reaction = AcidoBasique('H2O', 'CH3OH')
assert reaction.ambigue is True
assert len(reaction.equilibres_possibles) == 2
assert reaction.equation == 'H₂O + CH₄O -> HO⁻ + CH₅O⁺'
assert reaction.equilibres_possibles[1] == 'CH₄O + H₂O -> CH₃O⁻ + H₃O⁺'
assert 'Autre équilibre possible' in str(reaction)

# Roles et conjugues acide/base

assert couples.roles_acide_base(Ion('{CN -}')) == ['base']
conjugue = couples.deduire_conjugue(Ion('{CN -}'))
assert conjugue[0][0] == 'base'
assert conjugue[0][1].notation_symbole(A=False, Z=False) == 'HCN'

# Affichage detaille des etapes

AcidoBasique('{C3H5O2 -}', '{H3O +}', afficher=True)

# Polyacide, neutralisation complete par une base forte

reaction = AcidoBasique('{H3PO4}', '{HO -}')
assert reaction.equation == 'H₃PO₄ + 3 HO⁻ -> PO₄³⁻ + 3 H₂O'
assert reaction.don == 'H₃PO₄ -> PO₄³⁻ + 3 H⁺'

reaction = AcidoBasique('H2SO4', '{HO -}')
assert reaction.equation == 'H₂SO₄ + 2 HO⁻ -> SO₄²⁻ + 2 H₂O'
