# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

import io
import contextlib
import unittest

from atomion import *
from atomion import couples
from atomion.utile import params


class TestAcidoBasique(unittest.TestCase):

    def setUp(self):
        self.reaction = AcidoBasique('{C3H5O2 -}', '{H3O +}')

    def test_don(self):
        self.assertEqual(
            self.reaction.don,
            'H₃O⁺ -> H₂O + H⁺'
        )

    def test_gain(self):
        self.assertEqual(
            self.reaction.gain,
            'C₃H₅O₂⁻ + H⁺ -> C₃H₆O₂'
        )

    def test_equation(self):
        self.assertEqual(
            self.reaction.equation,
            'H₃O⁺ + C₃H₅O₂⁻ -> H₂O + C₃H₆O₂'
        )


class TestRolesAcideBase(unittest.TestCase):

    def test_anions(self):
        self.assertEqual(
            couples.roles_acide_base(Ion('{CN -}')),
            ['base']
        )
        self.assertEqual(
            couples.roles_acide_base(Ion('{CH3COO -}')),
            ['base']
        )
        conjugue = couples.deduire_conjugue(Ion('{CN -}'))
        self.assertEqual(len(conjugue), 1)
        self.assertEqual(conjugue[0][0], 'base')
        self.assertEqual(
            conjugue[0][1].notation_symbole(A=False, Z=False),
            'HCN'
        )

    def test_cations(self):
        self.assertEqual(
            couples.roles_acide_base(Ion('{NH4 +}')),
            ['acide']
        )
        self.assertEqual(
            couples.roles_acide_base(Ion('{C2H5NH3 +}')),
            ['acide']
        )
        conjugue = couples.deduire_conjugue(Ion('{C2H5NH3 +}'))
        self.assertEqual(conjugue[0][0], 'acide')
        self.assertEqual(
            conjugue[0][1].notation_symbole(A=False, Z=False),
            'C₂H₇N'
        )

    def test_neutres(self):
        self.assertEqual(
            couples.roles_acide_base(Molecule('HF')),
            ['acide']
        )
        self.assertEqual(
            couples.roles_acide_base(Molecule('HBr')),
            ['acide']
        )
        self.assertEqual(
            couples.roles_acide_base(Molecule('NH3')),
            ['base']
        )
        self.assertEqual(
            couples.roles_acide_base(Molecule('CH3NH2')),
            ['base']
        )
        conjugue = couples.deduire_conjugue(Molecule('HBr'))
        self.assertEqual(conjugue[0][0], 'acide')
        self.assertEqual(
            conjugue[0][1].notation_symbole(A=False, Z=False),
            'Br⁻'
        )

    def test_spectatrice(self):
        cation = Ion('{N(CH3)4 +}')
        self.assertEqual(couples.roles_acide_base(cation), [])
        self.assertTrue(couples.est_spectatrice(cation))
        self.assertTrue(couples.est_spectatrice(Molecule('CH4')))

        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            couples.get_produit(cation, 'acide/base')
        self.assertIn('spectatrice', str(contexte.exception))

    def test_ampholytes(self):
        for espece in (
            Ion('{HCO3 -}'),
            Ion('{HSO4 -}'),
            Ion('{H2PO4 -}'),
            Ion('{HS -}'),
            Molecule('H2O'),
        ):
            self.assertEqual(
                sorted(couples.roles_acide_base(espece)),
                ['acide', 'base']
            )

        conjugues = couples.deduire_conjugue(Ion('{HCO3 -}'))
        self.assertEqual(
            [
                (role, espece.notation_symbole(A=False, Z=False))
                for role, espece in conjugues
            ],
            [
                ('acide', 'CO₃²⁻'),
                ('base', 'H₂CO₃')
            ]
        )

    def test_get_produit_deduit(self):
        produits = couples.get_produit(Molecule('HBr'), 'acide/base')
        self.assertEqual(len(produits), 1)
        self.assertEqual(produits[0][0], 'acide')
        self.assertEqual(
            produits[0][1].notation_symbole(A=False, Z=False),
            'Br⁻'
        )

        produits = couples.get_produit(Ion('{CN -}'), 'acide/base')
        self.assertEqual(produits[0][0], 'base')
        self.assertEqual(
            produits[0][1].notation_symbole(A=False, Z=False),
            'HCN'
        )

    def test_espece_indeterminee(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            couples.get_produit(Molecule('CH4'), 'acide/base')
        self.assertIn('spectatrice', str(contexte.exception))
        self.assertIn("n'est pas connu", str(contexte.exception))
        self.assertIn('ajouter', str(contexte.exception))


class TestAcidoBasiqueDeduction(unittest.TestCase):

    def test_anion_deduit(self):
        reaction = AcidoBasique('{CN -}', '{H3O +}')
        self.assertEqual(
            reaction.equation,
            'H₃O⁺ + CN⁻ -> H₂O + HCN'
        )
        self.assertFalse(reaction.ambigue)
        self.assertEqual(len(reaction.equilibres_possibles), 1)
        self.assertEqual(
            reaction.equilibres_possibles[0],
            reaction.equation
        )

    def test_cation_organique_deduit(self):
        reaction = AcidoBasique('{C2H5NH3 +}', 'NH3')
        self.assertEqual(
            reaction.equation,
            'C₂H₈N⁺ + NH₃ -> C₂H₇N + NH₄⁺'
        )

    def test_acide_neutre_deduit(self):
        reaction = AcidoBasique('HBr', 'NH3')
        self.assertEqual(
            reaction.equation,
            'HBr + NH₃ -> Br⁻ + NH₄⁺'
        )

    def test_base_neutre_deduite(self):
        reaction = AcidoBasique('CH3NH2', 'H2O')
        self.assertEqual(
            reaction.equation,
            'H₂O + CH₅N -> HO⁻ + CH₆N⁺'
        )

    def test_auto_protolyse(self):
        reaction = AcidoBasique('H2O', 'H2O')
        self.assertEqual(
            reaction.equation,
            'H₂O + H₂O -> HO⁻ + H₃O⁺'
        )
        self.assertFalse(reaction.ambigue)
        self.assertEqual(len(reaction.equilibres_possibles), 1)

    def test_ampholyte_hco3_base(self):
        reaction = AcidoBasique('{HCO3 -}', '{HO -}')
        self.assertEqual(
            reaction.equation,
            'HCO₃⁻ + HO⁻ -> CO₃²⁻ + H₂O'
        )

    def test_scenarios_multiples(self):
        reaction = AcidoBasique('H2O', 'CH3OH')
        self.assertTrue(reaction.ambigue)
        self.assertEqual(len(reaction.equilibres_possibles), 2)
        self.assertEqual(
            reaction.equation,
            'H₂O + CH₄O -> HO⁻ + CH₅O⁺'
        )
        self.assertEqual(
            reaction.equilibres_possibles[1],
            'CH₄O + H₂O -> CH₃O⁻ + H₃O⁺'
        )
        self.assertIn(
            'Autre équilibre possible',
            str(reaction)
        )
        self.assertIn(
            'CH₄O + H₂O -> CH₃O⁻ + H₃O⁺',
            str(reaction)
        )

    def test_rejet_carbonate_base_faible(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            AcidoBasique('{HCO3 -}', 'NH3')
        self.assertIn(
            'Impossible de déterminer le couple acide/base conjugué',
            str(contexte.exception)
        )


class TestAcidoBasiquePolyacide(unittest.TestCase):

    def test_h3po4_base_forte(self):
        reaction = AcidoBasique('{H3PO4}', '{HO -}')
        self.assertEqual(
            reaction.equation,
            'H₃PO₄ + 3 HO⁻ -> PO₄³⁻ + 3 H₂O'
        )

    def test_h2so4_base_forte(self):
        reaction = AcidoBasique('H2SO4', '{HO -}')
        self.assertEqual(
            reaction.equation,
            'H₂SO₄ + 2 HO⁻ -> SO₄²⁻ + 2 H₂O'
        )

    def test_polyacide_base_faible(self):
        reaction = AcidoBasique('H3PO4', 'NH3')
        self.assertEqual(
            reaction.equation,
            'H₃PO₄ + NH₃ -> H₂PO₄⁻ + NH₄⁺'
        )

    def test_molecule_neutre_sans_charge(self):
        self.assertIsInstance(Ion('{Ag}'), IonMonoAtomique)
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            Ion('{H3PO4}')
        self.assertIn('charge', str(contexte.exception))

    def test_affichage_polyacide(self):
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            AcidoBasique('{H3PO4}', '{HO -}', afficher=True)

        sortie = tampon.getvalue()
        self.assertIn('H₃PO₄ + 3 HO⁻', sortie)
        self.assertIn('PO₄³⁻ + 3 H₂O', sortie)
        self.assertNotIn('⁸⁻', sortie)

    def test_reactif_spectateur(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            AcidoBasique('{N(CH3)4 +}', '{H3O +}')
        self.assertIn('spectatrice', str(contexte.exception))

    def test_affichage_ambigu(self):
        self.calculatrice = params.calculatrice
        params.config(affichage='ascii')
        tampon = io.StringIO()

        try:
            with contextlib.redirect_stdout(tampon):
                AcidoBasique('H2O', 'CH3OH', afficher=True)
        finally:
            params.config(calculatrice=self.calculatrice)

        sortie = tampon.getvalue()
        self.assertIn('Reaction acido-basique', sortie)
        self.assertIn('Autre equilibre possible', sortie)
        self.assertIn('CH4O + H2O', sortie)
        self.assertIn('{CH3O 1-} + {H3O 1+}', sortie)


if __name__ == '__main__':
    unittest.main()
