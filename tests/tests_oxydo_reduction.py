# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

import contextlib
import io
import unittest

from atomion import *
from atomion import couples
from atomion.utile import params


class TestOxydoReduction(unittest.TestCase):

    def setUp(self):
        self.oxydoR = OxydoReduction(Ion('{Cr2O7 2-}'), Atome('Fe'))

    def test_don(self):
        self.assertEqual(
            self.oxydoR.don,
            'Fe -> Fe²⁺ + 2 e⁻'
        )

    def test_gain(self):
        self.assertEqual(
            self.oxydoR.gain,
            'Cr₂O₇²⁻ + 14 H⁺ + 6 e⁻ -> 2 Cr³⁺ + 7 H₂O'
        )

    def test_equation(self):
        self.assertEqual(
            self.oxydoR.equation,
            '3 Fe + Cr₂O₇²⁻ + 14 H⁺ -> 3 Fe²⁺ + 2 Cr³⁺ + 7 H₂O'
        )


class TestNombreOxydation(unittest.TestCase):

    def test_exemples_reference(self):
        self.assertEqual(nombre_oxydation(Ion('{Cr2O7 2-}'), 'Cr'), 6)
        self.assertEqual(nombre_oxydation(Ion('{MnO4 -}'), 'Mn'), 7)
        self.assertEqual(nombre_oxydation(Molecule('MnO2'), 'Mn'), 4)
        self.assertEqual(nombre_oxydation(Ion('{Fe 2+}'), 'Fe'), 2)
        self.assertEqual(nombre_oxydation(Ion('{Fe 3+}'), 'Fe'), 3)
        self.assertEqual(nombre_oxydation(Atome('Fe'), 'Fe'), 0)

    def test_halogenes(self):
        self.assertEqual(nombre_oxydation(Molecule('Cl2'), 'Cl'), 0)
        self.assertEqual(nombre_oxydation(Ion('{Cl -}'), 'Cl'), -1)
        self.assertEqual(nombre_oxydation(Molecule('I2'), 'I'), 0)
        self.assertEqual(nombre_oxydation(Ion('{I -}'), 'I'), -1)

    def test_regles_o_h_et_composes(self):
        self.assertEqual(nombre_oxydation(Molecule('H2O'), 'H'), 1)
        self.assertEqual(nombre_oxydation(Molecule('H2O2'), 'O'), -1)
        self.assertEqual(nombre_oxydation(Molecule('Fe2O3'), 'Fe'), 3)
        self.assertEqual(
            nombre_oxydation(Molecule('KMnO4', verif_stable=False), 'Mn'), 7
        )
        self.assertEqual(
            nombre_oxydation(Molecule('K2Cr2O7', verif_stable=False), 'Cr'), 6
        )
        self.assertEqual(nombre_oxydation(Ion('{SO4 2-}'), 'S'), 6)

    def test_element_central_par_defaut(self):
        self.assertEqual(nombre_oxydation(Ion('{Cr2O7 2-}')), 6)
        self.assertEqual(nombre_oxydation(Ion('{MnO4 -}')), 7)

    def test_afficher_detail(self):
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            nombre_oxydation(Ion('{Cr2O7 2-}'), 'Cr', afficher=True)

        sortie = tampon.getvalue()
        self.assertIn('ON(Cr) = +6', sortie)
        self.assertIn('Charge globale : -2', sortie)
        self.assertIn('O : 7 x (-2) = -14', sortie)

    def test_erreurs(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            nombre_oxydation(Ion('{Fe 2+}'), 'O')
        self.assertIn("n'est pas présent", str(contexte.exception))

        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            nombre_oxydation(Molecule('Fe3O4'), 'Fe')
        self.assertIn('pas entier', str(contexte.exception))


class TestDeductionOxydoreduction(unittest.TestCase):

    def test_couple_inconnu_deduit(self):
        produits = couples.get_produit(Ion('{Fe 3+}'), 'oxydoreduction')
        self.assertEqual(len(produits), 1)
        self.assertEqual(produits[0][0], 'oxydant')
        self.assertEqual(
            produits[0][1].notation_symbole(A=False, Z=False),
            'Fe²⁺'
        )

    def test_halogenes_deduits(self):
        produits = couples.get_produit(Molecule('I2'), 'oxydoreduction')
        self.assertEqual(produits[0][0], 'oxydant')
        self.assertEqual(
            produits[0][1].notation_symbole(A=False, Z=False), 'I⁻'
        )

        produits = couples.get_produit(Ion('{I -}'), 'oxydoreduction')
        self.assertEqual(produits[0][0], 'reducteur')
        self.assertEqual(
            produits[0][1].notation_symbole(A=False, Z=False), 'I₂'
        )

    def test_roles_redox(self):
        self.assertEqual(
            couples.role_oxydation(Ion('{Cr2O7 2-}')), 'oxydant'
        )
        self.assertEqual(
            couples.role_oxydation(Ion('{Cr 3+}')), 'reducteur'
        )
        self.assertEqual(couples.role_oxydation(Atome('Fe')), 'reducteur')
        self.assertEqual(
            couples.role_oxydation(Ion('{Fe 2+}')), 'amphotere'
        )
        self.assertEqual(
            couples.role_oxydation(Ion('{Fe 3+}')), 'oxydant'
        )
        self.assertEqual(couples.role_oxydation(Ion('{I -}')), 'reducteur')

    def test_couple_toujours_inconnu(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            couples.get_produit(Atome('Si'), 'oxydoreduction')
        message = str(contexte.exception)
        self.assertIn("n'est pas connu", message)
        self.assertIn("état d'oxydation stable", message)
        self.assertIn('ajouter', message)


class TestOxydoReductionDeduction(unittest.TestCase):

    def test_mn04_et_fe(self):
        self.assertEqual(
            OxydoReduction(Ion('{MnO4 -}'), Atome('Fe')).equation,
            '5 Fe + 2 MnO₄⁻ + 16 H⁺ -> 5 Fe²⁺ + 2 Mn²⁺ + 8 H₂O'
        )

    def test_mn04_et_oxalate(self):
        self.assertEqual(
            OxydoReduction(Ion('{MnO4 -}'), Ion('{C2O4 2-}')).equation,
            '5 C₂O₄²⁻ + 2 MnO₄⁻ + 16 H⁺ -> 10 CO₂ + 2 Mn²⁺ + 8 H₂O'
        )
        self.assertEqual(nombre_oxydation(Ion('{C2O4 2-}'), 'C'), 3)
        self.assertEqual(nombre_oxydation(Molecule('CO2'), 'C'), 4)
        self.assertEqual(nombre_oxydation(Molecule('CH4'), 'C'), -4)

    def test_mn04_et_fe2(self):
        self.assertEqual(
            OxydoReduction(Ion('{MnO4 -}'), Ion('{Fe 2+}')).equation,
            '5 Fe²⁺ + MnO₄⁻ + 8 H⁺ -> 5 Fe³⁺ + Mn²⁺ + 4 H₂O'
        )

    def test_fe_et_fe3(self):
        self.assertEqual(
            OxydoReduction(Atome('Fe'), Ion('{Fe 3+}')).equation,
            'Fe + 2 Fe³⁺ -> 3 Fe²⁺'
        )

    def test_halogenes(self):
        self.assertEqual(
            OxydoReduction(Molecule('Cl2'), Ion('{I -}')).equation,
            '2 I⁻ + Cl₂ -> I₂ + 2 Cl⁻'
        )
        self.assertEqual(
            OxydoReduction(Ion('{Fe 3+}'), Ion('{I -}')).equation,
            '2 I⁻ + 2 Fe³⁺ -> I₂ + 2 Fe²⁺'
        )

    def test_demi_equation_fe(self):
        equation = DemiEquation(Ion('{Fe 2+}'), Ion('{Fe 3+}'))
        equation.equilibrer()
        self.assertEqual(str(equation), 'Fe²⁺ -> Fe³⁺ + e⁻')

    def test_regle_du_gamma(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            OxydoReduction(Ion('{Fe 3+}'), Ion('{Cl -}'))
        self.assertIn('thermodynamiquement', str(contexte.exception))
        self.assertIn('gamma', str(contexte.exception))


class TestOxydoReductionAffichage(unittest.TestCase):

    def setUp(self):
        self.calculatrice = params.calculatrice

    def tearDown(self):
        params.config(calculatrice=self.calculatrice)

    def test_afficher_avec_espece_deduite(self):
        params.config(affichage='ascii')
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            OxydoReduction(Atome('Fe'), Ion('{Fe 3+}'), afficher=True)

        sortie = tampon.getvalue()
        self.assertIn('Fe + 2 {Fe 3+}', sortie)
        self.assertIn('3 {Fe 2+}', sortie)
        self.assertIn('Resultat', sortie)

    def test_afficher_oxalate(self):
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            OxydoReduction('{MnO4 -}', '{C2O4 2-}', afficher=True)

        sortie = tampon.getvalue()
        self.assertIn('2 MnO₄⁻ + 16 H⁺ + 5 C₂O₄²⁻', sortie)
        self.assertIn('10 CO₂', sortie)
        self.assertIn('2 Mn²⁺', sortie)


if __name__ == '__main__':
    unittest.main()
