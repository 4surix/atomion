# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

import unittest

from atomion import *


class TestReactionQuantitesReactifs(unittest.TestCase):

    def setUp(self):
        self.reaction = Reaction(
            equation = Equation('Al + O2 -> Al2O3'),
            quantites_reactifs = {Atome('Al'): 1.6, Molecule('O2'): 1.3}
        )

    def test_initial(self):
        self.assertEqual(
            self.reaction.initial(),
            {
                Atome('Al'): 1.6,
                Molecule('O2'): 1.3,
                Molecule('Al2O3'): 0
            }
        )

    def test_intermediaire(self):
        self.assertEqual(
            self.reaction.intermediaire(0.1),
            {
                Atome('Al'): 1.2,
                Molecule('O2'): 1.0,
                Molecule('Al2O3'): 0.2
            }
        )

    def test_final(self):
        self.assertEqual(
            self.reaction.final(),
            {
                Atome('Al'): 0.0,
                Molecule('O2'): 0.1,
                Molecule('Al2O3'): 0.8
            }
        )

    def test_reactifs_limitants(self):
        self.assertEqual(
            self.reaction.reactifs_limitants(),
            [Atome('Al')]
        )


class TestReactionQuantitesProduits(unittest.TestCase):

    def setUp(self):
        self.reaction = Reaction(
            equation = Equation('Al + O2 -> Al2O3'),
            quantites_produits = {Molecule('Al2O3'): 0.7}
        )

    def test_initial(self):
        self.assertEqual(
            self.reaction.initial(),
            {
                Atome('Al'): 1.4,
                Molecule('O2'): 1.05,
                Molecule('Al2O3'): 0
            }
        )

    def test_intermediaire(self):
        self.assertEqual(
            self.reaction.intermediaire(0.1),
            {
                Atome('Al'): 1.0,
                Molecule('O2'): 0.75,
                Molecule('Al2O3'): 0.2
            }
        )

    def test_final(self):
        self.assertEqual(
            self.reaction.final(),
            {
                Atome('Al'): 0,
                Molecule('O2'): 0,
                Molecule('Al2O3'): 0.7
            }
        )

    def test_reactifs_limitants(self):
        self.assertEqual(
            self.reaction.reactifs_limitants(),
            [Atome('Al'), Molecule('O2')]
        )


class TestReactionClesTexte(unittest.TestCase):

    def test_quantites_reactifs_texte(self):
        reaction = Reaction(
            equation='Al + O2 -> Al2O3',
            quantites_reactifs={'Al': 1.6, 'O2': 1.3}
        )

        self.assertEqual(
            reaction.initial(),
            {
                Atome('Al'): 1.6,
                Molecule('O2'): 1.3,
                Molecule('Al2O3'): 0
            }
        )

    def test_quantites_produits_texte(self):
        reaction = Reaction(
            equation='Al + O2 -> Al2O3',
            quantites_produits={'Al2O3': 0.7}
        )

        self.assertEqual(reaction.x_max(), 0.35)
        self.assertEqual(reaction.initial()[Atome('Al')], 1.4)

    def test_quantites_reactifs_ions_texte(self):
        reaction = Reaction(
            equation='Fe + {Cu 2+} -> {Fe 2+} + Cu',
            quantites_reactifs={'Fe': 0.5, '{Cu 2+}': 0.3}
        )

        self.assertEqual(
            reaction.initial(),
            {
                Atome('Fe'): 0.5,
                Ion('{Cu 2+}'): 0.3,
                Ion('{Fe 2+}'): 0,
                Atome('Cu'): 0
            }
        )
        self.assertIn(Atome('Fe'), reaction.quantites_reactifs)
        self.assertIn(Ion('{Cu 2+}'), reaction.quantites_reactifs)


class TestReactionTableauAvancement(unittest.TestCase):

    def setUp(self):
        self.calculatrice = params.calculatrice
        params.config(affichage='unicode')
        self.reaction = Reaction(
            equation = Equation('Al + O2 -> Al2O3'),
            quantites_reactifs = {Atome('Al'): 1.6, Molecule('O2'): 1.3}
        )

    def tearDown(self):
        params.config(calculatrice=self.calculatrice)

    def test_x_max(self):
        self.assertEqual(self.reaction.x_max(), 0.4)

        reaction = Reaction(
            equation = Equation('Al + O2 -> Al2O3'),
            quantites_produits = {Molecule('Al2O3'): 0.7}
        )
        self.assertEqual(reaction.x_max(), 0.35)

    def test_tableau_avancement(self):
        self.assertEqual(
            self.reaction.tableau_avancement(),
            '\n'.join([
                '                       | 4 Al           + 3 O₂          --> 2 Al₂O₃      |',
                '| ETAT    | AVANCEMENT | QUANTITE MATIERE                                |',
                '|---------|------------|----------------|----------------|---------------|',
                '| INITIAL | 0          | nᵢ(Al)         | nᵢ(O₂)         | 0             |',
                '|         |            | 1.6            | 1.3            | 0             |',
                '| INTER.  | x          | nᵢ(Al) - 4x    | nᵢ(O₂) - 3x    | 2x            |',
                '|         |            | 0.8            | 0.7            | 0.4           |',
                '| FINAL   | xₘₐₓ       | nᵢ(Al) - 4xₘₐₓ | nᵢ(O₂) - 3xₘₐₓ | 2xₘₐₓ         |',
                '|         |            | 0              | 0.1            | 0.8           |',
                'Réactif limitant : Al (xₘₐₓ = 0.4)'
            ])
        )

    def test_tableau_avancement_x_personnalise(self):
        lignes = self.reaction.tableau_avancement(x=0.1).split('\n')
        self.assertEqual(
            lignes[6],
            '|         |            | 1.2            | 1              | 0.2           |'
        )

    def test_tableau_avancement_plusieurs_limitants(self):
        reaction = Reaction(
            equation = Equation('Al + O2 -> Al2O3'),
            quantites_produits = {Molecule('Al2O3'): 0.7}
        )
        tableau = reaction.tableau_avancement()
        self.assertIn(
            'Réactifs limitants : Al, O₂ (xₘₐₓ = 0.35)',
            tableau
        )
        self.assertIn(
            '|         |            | 0              | 0              | 0.7           |',
            tableau
        )

    def test_tableau_avancement_ascii(self):
        params.config(affichage='ascii')
        reaction = Reaction(
            equation = Equation('Al + O2 -> Al2O3'),
            quantites_reactifs = {Atome('Al'): 1.6, Molecule('O2'): 1.3}
        )
        tableau = reaction.tableau_avancement()
        self.assertIn(
            '| INITIAL | 0          | ni(Al)         | ni(O2)         | 0             |',
            tableau
        )
        self.assertIn(
            '| FINAL   | xmax       | ni(Al) - 4xmax | ni(O2) - 3xmax | 2xmax         |',
            tableau
        )
        self.assertIn(
            'Reactif limitant : Al (xmax = 0.4)',
            tableau
        )

    def test_tableau_avancement_x_invalide(self):
        with self.assertRaises(exception.ValeurIncorrecte):
            self.reaction.tableau_avancement(x=-1)
        with self.assertRaises(exception.ValeurIncorrecte):
            self.reaction.tableau_avancement(x=1)


if __name__ == '__main__':
    unittest.main()
