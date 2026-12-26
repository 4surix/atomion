# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------


"""

Module utilitaire pour les atomes, ions et molécules.

Ce module a pour but de manipuler des atomes, ions et molécules,
 ainsi que d'avoir des informations respectives à ces éléments.

Je suis très loin d'être proffesionelle dans ce domaine,
 donc il est fort probable qu'il y est des erreurs.

Toutes amélioration et suggestion sont la bienvenue.

Lien du github : https://github.com/4surix/atomion

"""


__version__ = '1.9.0'


from . import exception
from .objets import *
from .utile import mol, params
from .utile.acido_basique import AcidoBasique
from .utile.equation import DemiEquation, Equation, Reaction
from .utile.oxydo_etats import (
    bornes_oxydation,
    nombre_oxydation,
    role_oxydation
)
from .utile.oxydo_reduction import OxydoReduction
from .utile.physique import (
    concentration_massique,
    concentration_molaire,
    energie_nucleaire,
    masse_molaire,
    pH,
    pH_tampon,
    quantite_matiere
)

__all__ = (
    'AcidoBasique',
    'Atome',
    'DemiEquation',
    'Electron',
    # Équations et réactions
    'Equation',
    'Ion',
    'IonMonoAtomique',
    'IonPolyAtomique',
    'Liaison',
    'Molecule',
    'MoleculeOrganique',
    'Neutron',
    'Noyau',
    'OxydoReduction',
    'Proton',
    'QDown',
    'QUp',
    # Objets
    'Quark',
    'Reaction',
    'bornes_oxydation',
    # Grandeurs physiques
    'concentration_massique',
    'concentration_molaire',
    'energie_nucleaire',
    'exception',
    'masse_molaire',
    'mol',
    'nombre_oxydation',
    'pH',
    'pH_tampon',
    # Divers
    'params',
    'quantite_matiere',
    'role_oxydation',
)
