# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

import unittest

from atomion import *


class TestException(unittest.TestCase):

    def test_molecule_instable(self):
        self.assertRaises(
            exception.Instable,
            lambda: Molecule('LiC')
        )

    def test_proton_instable(self):
        self.assertRaises(
            exception.Instable,
            lambda: QUp('R') + QUp('V') + QDown('V')
        )

    def test_neutron_instable(self):
        self.assertRaises(
            exception.Instable,
            lambda: QUp('R') + QDown('V') + QDown('V')
        )

    def test_atome_valeurIncorrecte(self):
        self.assertRaises(
            exception.ValeurIncorrecte,
            lambda: Atome('Carbone')
        )

    def test_molecule_valeurIncorrecte_nombre(self):
        self.assertRaises(
            exception.ValeurIncorrecte,
            lambda: Molecule('C')
        )

    def test_molecule_valeurIncorrecte_gazNoble(self):
        self.assertRaises(
            exception.ValeurIncorrecte,
            lambda: Molecule('HeNTaI')
        )

    def test_atome_incompatible(self):
        self.assertRaises(
            exception.Incompatible,
            lambda: Atome('C') + 2
        )

    def test_equation_sans_fleche(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            Equation('H2 + O2')
        self.assertIn("flèche", str(contexte.exception))

    def test_equation_cote_vide(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            Equation('H2 + O2 -> ')
        self.assertIn("au moins une espèce", str(contexte.exception))

    def test_equation_charges_impossibles(self):
        equation = Equation('{Na +} + Cl -> Na + {Cl -}')
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            equation.equilibrer()
        self.assertIn(
            "Impossible d'équilibrer les charges",
            str(contexte.exception)
        )

    def test_reaction_quantite_negative(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            Reaction(
                equation = Equation('Al + O2 -> Al2O3'),
                quantites_reactifs = {Atome('Al'): -1, Molecule('O2'): 1}
            )
        self.assertIn("positifs ou nuls", str(contexte.exception))

    def test_reaction_quantite_manquante(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            Reaction(
                equation = Equation('Al + O2 -> Al2O3'),
                quantites_reactifs = {Atome('Al'): 1}
            )
        self.assertIn("quantité du réactif", str(contexte.exception))

    def test_oxydo_reduction_meme_role(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            OxydoReduction(Ion('{Ag +}'), Molecule('O2'))
        self.assertIn("oxydo-réduction", str(contexte.exception))

    def test_acido_basique_meme_role(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            AcidoBasique('{H3O +}', 'CH3COOH')
        self.assertIn("même rôle", str(contexte.exception))

    def test_couple_inconnu(self):
        with self.assertRaises(exception.ValeurIncorrecte) as contexte:
            DemiEquation(Molecule('H2'))
        self.assertIn("n'est pas connu", str(contexte.exception))


if __name__ == '__main__':
    unittest.main()
