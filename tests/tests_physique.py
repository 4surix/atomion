# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

import unittest

import atomion
from atomion import *
from atomion.utile import MeV, u


class TestMassesEtConcentrations(unittest.TestCase):

    def test_masse_molaire(self):
        self.assertAlmostEqual(
            masse_molaire(Molecule('H2O')), 18.015, delta=0.01
        )
        self.assertAlmostEqual(
            masse_molaire(Molecule('C6H12O6')), 180.156, delta=0.01
        )
        self.assertAlmostEqual(
            masse_molaire(Ion('Cl')), 35.45, delta=0.01
        )

    def test_masse_molaire_espece_invalide(self):
        with self.assertRaises(exception.ValeurIncorrecte):
            masse_molaire('H2O')

    def test_quantite_matiere(self):
        self.assertAlmostEqual(
            quantite_matiere(18.015, masse_molaire(Molecule('H2O'))),
            1,
            places=6
        )
        self.assertAlmostEqual(
            quantite_matiere(5.85, 58.5),
            0.1,
            places=6
        )

    def test_concentration_massique(self):
        # 100 mL = 0,1 L
        self.assertAlmostEqual(
            concentration_massique(5.85, 100 / 1000),
            58.5,
            places=6
        )

    def test_concentration_molaire(self):
        self.assertAlmostEqual(
            concentration_molaire(0.1, 0.5),
            0.2,
            places=6
        )

    def test_erreurs_valeurs_positives(self):
        with self.assertRaises(exception.ValeurIncorrecte):
            quantite_matiere(0, 18)
        with self.assertRaises(exception.ValeurIncorrecte):
            quantite_matiere(18, -1)
        with self.assertRaises(exception.ValeurIncorrecte):
            concentration_massique(5, 0)
        with self.assertRaises(exception.ValeurIncorrecte):
            concentration_molaire(-0.1, 1)
        with self.assertRaises(exception.ValeurIncorrecte):
            concentration_molaire('0.1', 1)


class TestPH(unittest.TestCase):

    def test_acide_fort(self):
        self.assertAlmostEqual(pH(0.01), 2, places=6)

    def test_base_forte(self):
        self.assertAlmostEqual(pH(0.01, base=True), 12, places=6)

    def test_acide_faible(self):
        self.assertAlmostEqual(pH(0.1, pKa=4.75), 2.88, delta=0.01)

    def test_base_faible(self):
        self.assertAlmostEqual(
            pH(0.1, pKa=9.25, base=True),
            11.13,
            delta=0.01
        )

    def test_solution_tampon(self):
        self.assertAlmostEqual(pH_tampon(4.75, 0.1, 0.1), 4.75, places=6)
        self.assertAlmostEqual(pH_tampon(4.75, 0.1, 1.0), 5.75, places=6)

    def test_erreurs_ph(self):
        with self.assertRaises(exception.ValeurIncorrecte):
            pH(0)
        with self.assertRaises(exception.ValeurIncorrecte):
            pH(-0.1)
        with self.assertRaises(exception.ValeurIncorrecte):
            pH(0.1, pKa='4.75')
        with self.assertRaises(exception.ValeurIncorrecte):
            pH_tampon(4.75, 0, 0.1)
        with self.assertRaises(exception.ValeurIncorrecte):
            pH_tampon('4.75', 0.1, 0.1)


class TestEnergieNucleaire(unittest.TestCase):

    def test_energie_un_u(self):
        energie = energie_nucleaire(u)
        self.assertAlmostEqual(energie, 1.4924e-10, delta=1e-13)
        self.assertAlmostEqual(energie / MeV, 931.5, delta=0.5)

    def test_variation_negative(self):
        self.assertLess(energie_nucleaire(-u), 0)

    def test_erreur(self):
        with self.assertRaises(exception.ValeurIncorrecte):
            energie_nucleaire('1e-27')


class TestExportsPhysique(unittest.TestCase):

    def test_fonctions_exportees(self):
        for nom in (
            'masse_molaire',
            'quantite_matiere',
            'concentration_massique',
            'concentration_molaire',
            'pH',
            'pH_tampon',
            'energie_nucleaire'
        ):
            self.assertIn(nom, atomion.__all__)


if __name__ == '__main__':
    unittest.main()
