# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

import contextlib
import io
import sys
import unittest

from pathlib import Path

# `mk_file_calculatrice` est à la racine du dépôt (ce n'est pas un paquet installé).
sys.path.insert(0, Path(__file__).resolve().parent.parent)

import atomion
import mk_file_calculatrice


def notations(espace):
    """Notations d'objets construits dans un espace de noms donne."""

    objets = [
        espace['Atome']('C'),
        espace['Atome']('H'),
        espace['Atome']('U'),
        espace['Ion']('CO3'),
        espace['Ion']('Cl'),
        espace['Ion']('Na'),
        espace['Ion']('Fe'),
        espace['Molecule']('H2O'),
        espace['Molecule']('CO2'),
        espace['Molecule']('C6H12O6'),
        espace['Proton'](1),
        espace['Neutron'](1),
        espace['Noyau'](espace['Proton'](6), espace['Neutron'](6))
    ]

    lignes = []

    for obj in objets:

        lignes.append(str(obj))
        lignes.append(obj.notation_symbole())

        couche = getattr(obj, 'notation_couche', None)

        if couche is not None:
            lignes.append(couche())

    return lignes


class TestCalculatrice(unittest.TestCase):

    def test_fichier_valide(self):

        texte = mk_file_calculatrice.generate()

        self.assertNotIn('CAPTURE FICHIER CALC', texte)

        # Aucun `typing` : MicroPython 1.9.4 n'en a pas, et les annotations
        # sont retirées à la génération.
        self.assertNotIn('typing', texte)

        espace = {}
        exec(compile(texte, 'atomion.py', 'exec'), espace)

        for nom in ('Atome', 'Molecule', 'Ion', 'Equation'):
            self.assertIn(nom, espace)

        for nom in ('params', 'mol', 'u', '__version__'):
            self.assertIn(nom, espace)

        self.assertEqual(espace['Atome']('C').symbole, 'C')
        self.assertEqual(
            str(espace['Equation']('H2 + O2 -> H2O').equilibrer()),
            '2 H2 + O2 -> 2 H2O'
        )

        self.assertIn('get_produit', espace)
        self.assertEqual(
            espace['get_produit'](
                espace['Atome']('Fe'), 'oxydoreduction'
            )[0][0],
            'reducteur'
        )

        espace['params'].config(affichage='ascii')
        reaction = espace['Reaction'](
            equation=espace['Equation']('Al + O2 -> Al2O3'),
            quantites_reactifs={
                espace['Atome']('Al'): 1.6,
                espace['Molecule']('O2'): 1.3
            }
        )
        tableau = reaction.tableau_avancement()
        self.assertIn('ni(Al)', tableau)
        self.assertIn('xmax', tableau)
        self.assertIn('Reactif limitant', tableau)

        tampon = io.StringIO()

        with contextlib.redirect_stdout(tampon):
            espace['Equation']('H2 + O2 -> H2O').equilibrer(afficher=True)
            espace['OxydoReduction'](
                espace['Molecule']('MnO2'),
                espace['Atome']('Ag'),
                afficher=True
            )
            espace['AcidoBasique'](
                '{C3H5O2 -}', '{H3O +}', afficher=True
            )

        sortie = tampon.getvalue()
        self.assertIn('2 H2 + O2 -> 2 H2O', sortie)
        self.assertIn('MnO2 + 4 {H 1+} + 2 Ag', sortie)
        self.assertIn('Demi-equation n°1', sortie)

        self.assertIn('masse_molaire', espace)
        self.assertAlmostEqual(
            espace['masse_molaire'](espace['Molecule']('H2O')),
            18.015,
            delta=0.01
        )
        self.assertAlmostEqual(espace['pH'](0.01), 2, places=6)
        self.assertGreater(espace['energie_nucleaire'](1.660538921e-27), 0)

    def test_deduction_acido_basique(self):
        """La deduction automatique des couples fonctionne dans le bundle."""
        espace = {}
        exec(
            compile(mk_file_calculatrice.generate(), 'atomion.py', 'exec'),
            espace
        )
        espace['params'].config(affichage='ascii')

        reaction = espace['AcidoBasique']('{CN -}', '{H3O +}')
        self.assertFalse(reaction.ambigue)
        self.assertEqual(
            str(reaction.equation),
            '{H3O 1+} + {CN 1-} -> H2O + HCN'
        )

        ambigue = espace['AcidoBasique']('H2O', 'CH3OH')
        self.assertTrue(ambigue.ambigue)
        self.assertEqual(len(ambigue.equilibres_possibles), 2)

    def test_deduction_oxydoreduction(self):
        """Le calcul d'ON et la deduction redox fonctionnent dans le bundle."""
        espace = {}
        exec(
            compile(mk_file_calculatrice.generate(), 'atomion.py', 'exec'),
            espace
        )
        espace['params'].config(affichage='ascii')

        self.assertEqual(
            espace['nombre_oxydation']('{Cr2O7 2-}', 'Cr'), 6
        )
        reaction = espace['OxydoReduction']('{MnO4 -}', '{Fe 2+}')
        self.assertEqual(
            str(reaction.equation),
            '5 {Fe 2+} + {MnO4 1-} + 8 {H 1+}'
            ' -> 5 {Fe 3+} + {Mn 2+} + 4 H2O'
        )

    def test_notations_identiques_au_paquet(self):
        """Le fichier unique doit afficher comme le paquet, au caractère près."""

        espace = {}
        exec(
            compile(mk_file_calculatrice.generate(), 'atomion.py', 'exec'),
            espace
        )

        # Le fichier unique démarre en mode calculatrice (ASCII) : on force le
        #  même profil des deux côtés avant de comparer.
        for parametres in (espace['params'], atomion.params):
            parametres.config(affichage = 'unicode')

        self.assertEqual(notations(espace), notations(vars(atomion)))


if __name__ == '__main__':
    unittest.main()
