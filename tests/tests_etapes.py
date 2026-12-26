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
from atomion.utile import params


class TestEquationEtapes(unittest.TestCase):

    def setUp(self):
        self.calculatrice = params.calculatrice
        params.config(affichage='unicode')

    def tearDown(self):
        params.config(calculatrice=self.calculatrice)

    def test_afficher_false_silencieux(self):
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            equation = Equation('H2 + O2 -> H2O')
            resultat = equation.equilibrer()

        self.assertEqual(tampon.getvalue(), '')
        self.assertIs(resultat, equation)
        self.assertEqual(str(equation), '2 H₂ + O₂ -> 2 H₂O')

    def test_enregistrer_sans_afficher(self):
        tampon = io.StringIO()
        equation = Equation('H2 + O2 -> H2O')

        with contextlib.redirect_stdout(tampon):
            equation.equilibrer(enregistrer=True)

        self.assertEqual(tampon.getvalue(), '')
        self.assertGreater(len(equation.etapes), 0)

    def test_equation_afficher_true(self):
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            Equation('Cu2S + Cu2O -> Cu + SO2').equilibrer(afficher=True)

        sortie = tampon.getvalue()
        self.assertIn("Équilibrage de l'équation", sortie)
        self.assertIn('  0. Cu₂S + Cu₂O', sortie)
        self.assertIn('Résultat', sortie)
        self.assertIn('Cu₂S + 2 Cu₂O -> 6 Cu + SO₂', sortie)

    def test_demi_equation_afficher_true(self):
        tampon = io.StringIO()
        equation = DemiEquation('Cl2', '{Cl -}')

        with contextlib.redirect_stdout(tampon):
            equation.equilibrer(afficher=True)

        sortie = tampon.getvalue()
        self.assertEqual(len(equation.etapes), 5)
        self.assertIn('Demi-équation', sortie)
        self.assertIn('  4. Cl₂ + 2 e⁻', sortie)
        self.assertIn('= 2 Cl⁻', sortie)


class TestOxydoReductionEtapes(unittest.TestCase):

    def setUp(self):
        self.calculatrice = params.calculatrice

    def tearDown(self):
        params.config(calculatrice=self.calculatrice)

    def test_afficher_false_silencieux(self):
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            OxydoReduction(Molecule('MnO2'), Atome('Ag'))

        self.assertEqual(tampon.getvalue(), '')

    def test_exemple_mno2_ag_ascii(self):
        params.config(affichage='ascii')
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            OxydoReduction(Molecule('MnO2'), Atome('Ag'), afficher=True)

        attendu = '\n'.join([
            'Couples :',
            '  1. MnO2 / {Mn 2+}',
            '  2. Ag / {Ag 1+}',
            '',
            'MnO2 reagit avec Ag',
            '',
            'Demi-equation couple n°1',
            '  0. MnO2                       = {Mn 2+}',
            '  1. MnO2                       = {Mn 2+}',
            '  2. MnO2                       = {Mn 2+} + 2 H2O',
            '  3. MnO2 + 4 {H 1+}            = {Mn 2+} + 2 H2O',
            '  4. MnO2 + 4 {H 1+} + 2 e-     = {Mn 2+} + 2 H2O',
            '',
            'Demi-equation couple n°2',
            '  0. Ag                         = {Ag 1+}',
            '  1. Ag                         = {Ag 1+}',
            '  2. Ag                         = {Ag 1+}',
            '  3. Ag                         = {Ag 1+}',
            '  4. Ag                         = {Ag 1+} + e-',
            '',
            'Electrons echanges',
            '  Couple 1: 2 e-',
            '  Couple 2: 1 e-',
            '',
            'Equilibre des electrons',
            '  MnO2 + 4 {H 1+} + 2 e-        = {Mn 2+} + 2 H2O',
            '  2 Ag                          = 2 {Ag 1+} + 2 e-',
            '',
            'Resultat',
            '  MnO2 + 4 {H 1+} + 2 Ag        = {Mn 2+} + 2 H2O + 2 {Ag 1+}'
        ]) + '\n'

        self.assertEqual(tampon.getvalue(), attendu)

    def test_exemple_mno2_ag_unicode(self):
        params.config(affichage='unicode')
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            OxydoReduction(Molecule('MnO2'), Atome('Ag'), afficher=True)

        sortie = tampon.getvalue()
        self.assertIn('1. MnO₂ / Mn²⁺', sortie)
        self.assertIn('2. Ag / Ag⁺', sortie)
        self.assertIn('MnO₂ + 4 H⁺ + 2 e⁻', sortie)
        self.assertIn('2 Ag', sortie)
        self.assertIn('= 2 Ag⁺ + 2 e⁻', sortie)
        self.assertIn('MnO₂ + 4 H⁺ + 2 Ag', sortie)
        self.assertIn('Résultat', sortie)


class TestAcidoBasiqueEtapes(unittest.TestCase):

    def setUp(self):
        self.calculatrice = params.calculatrice
        params.config(affichage='ascii')

    def tearDown(self):
        params.config(calculatrice=self.calculatrice)

    def test_afficher_false_silencieux(self):
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            AcidoBasique('{C3H5O2 -}', '{H3O +}')

        self.assertEqual(tampon.getvalue(), '')

    def test_afficher_true(self):
        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            AcidoBasique('{C3H5O2 -}', '{H3O +}', afficher=True)

        sortie = tampon.getvalue()
        self.assertIn('Reaction acido-basique', sortie)
        self.assertIn('Demi-equation n°1', sortie)
        self.assertIn('Demi-equation n°2', sortie)
        self.assertIn('Resultat', sortie)
        self.assertIn('= H2O + C3H6O2', sortie)


if __name__ == '__main__':
    unittest.main()
