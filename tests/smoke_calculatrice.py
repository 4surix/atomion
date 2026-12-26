# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

"""Test de fumee execute par MicroPython 1.9.4 (calculatrice).

https://en.wikipedia.org/wiki/Smoke_testing_(software)

Ce script ne depend que du fichier unique `atomion.py`
 produit par `mk_file_calculatrice.py`
 et doit donc rester compatible MicroPython 1.9.4 :
 pas de f-string, pas d'`unittest`, pas de `typing`.

Usage :
    cd <dossier contenant atomion.py>
    micropython smoke_calculatrice.py
"""

import atomion


# Le mode calculatrice doit etre actif : sinon ce test ne verifie rien.
assert atomion.params.calculatrice is True, 'mode calculatrice inactif'

# Objets et tableau periodique
assert atomion.Atome('C').symbole == 'C'
assert atomion.Atome('C').notation_symbole() == 'C'

# Ions (affichage ASCII propre au mode calculatrice)
assert atomion.Ion('Cl').notation_symbole() == '{Cl 1-}'
assert atomion.Ion('CO3').notation_symbole() == '{CO3 2-}'

# Molecules et equations
assert atomion.Molecule('H2O').notation_symbole() == 'H2O'
assert (
    str(atomion.Equation('H2 + O2 -> H2O').equilibrer())
    == '2 H2 + O2 -> 2 H2O'
)

# Regression : `couples` doit etre present dans le fichier unique
couple = atomion.get_produit(atomion.Atome('Fe'), 'oxydoreduction')
assert couple[0][0] == 'reducteur', couple

# Tableau d'avancement en mode calculatrice (ASCII)
reaction = atomion.Reaction(
    equation=atomion.Equation('Al + O2 -> Al2O3'),
    quantites_reactifs={
        atomion.Atome('Al'): 1.6,
        atomion.Molecule('O2'): 1.3
    }
)
tableau = reaction.tableau_avancement()
assert 'ni(Al)' in tableau, tableau
assert 'xmax' in tableau, tableau
assert 'Reactif limitant' in tableau, tableau

# Cles textuelles pour les quantites
reaction_texte = atomion.Reaction(
    equation='Al + O2 -> Al2O3',
    quantites_reactifs={'Al': 1.6, 'O2': 1.3}
)
assert atomion.Atome('Al') in reaction_texte.quantites_reactifs
assert atomion.Molecule('O2') in reaction_texte.quantites_reactifs

# Affichage des etapes d'equilibrage (mode calculatrice ASCII)
etapes = atomion.Equation('H2 + O2 -> H2O')
etapes.equilibrer(afficher=True)
assert str(etapes) == '2 H2 + O2 -> 2 H2O', str(etapes)

atomion.OxydoReduction(
    atomion.Molecule('MnO2'), atomion.Atome('Ag'), afficher=True
)

# Deduction automatique d'un couple acide/base absent du dictionnaire
reaction_acido = atomion.AcidoBasique('{CN -}', '{H3O +}')
assert reaction_acido.ambigue is False, reaction_acido.ambigue
assert str(reaction_acido.equation) == '{H3O 1+} + {CN 1-} -> H2O + HCN'

reaction_ambigue = atomion.AcidoBasique('H2O', 'CH3OH')
assert reaction_ambigue.ambigue is True
assert len(reaction_ambigue.equilibres_possibles) == 2

# Nombre d'oxydation et deduction oxydo-reduction
assert atomion.nombre_oxydation(atomion.Ion('{Cr2O7 2-}'), 'Cr') == 6
assert atomion.nombre_oxydation(atomion.Ion('{MnO4 -}'), 'Mn') == 7
reaction_ox = atomion.OxydoReduction('{MnO4 -}', '{Fe 2+}')
assert (
    str(reaction_ox.equation)
    == '5 {Fe 2+} + {MnO4 1-} + 8 {H 1+}'
       ' -> 5 {Fe 3+} + {Mn 2+} + 4 H2O'
), str(reaction_ox.equation)
reaction_ox_halogene = atomion.OxydoReduction('Cl2', '{I -}')
assert (
    str(reaction_ox_halogene.equation)
    == '2 {I 1-} + Cl2 -> I2 + 2 {Cl 1-}'
), str(reaction_ox_halogene.equation)

# Grandeurs physiques
assert abs(
    atomion.masse_molaire(atomion.Molecule('H2O')) - 18.015
) < 0.01
assert abs(atomion.pH(0.01) - 2) < 1e-6
assert abs(atomion.concentration_molaire(0.1, 0.5) - 0.2) < 1e-6
assert atomion.energie_nucleaire(1e-27) > 0

print('OK')
