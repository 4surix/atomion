# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# --------------------------------------------------------------------------

"""Objets Ion, IonMonoAtomique, IonPolyAtomique."""

from __future__ import annotations

from typing import Any, List, Optional, Tuple, Union

from .. import exception, objets, utile


def decode_notation(
        notation:str,
        charge:Union[int, None]
    ) -> Tuple[str, Union[int, None]]:

    notation = notation.strip()

    if notation[0] == '{' and notation[-1] == '}':

        args = notation[1:-1].split(' ')
        notation = args.pop(0)

        if args: # {Ag 2+}
            charge = args.pop(0)

            charge = int(
                # '2+' -> '+'
                charge[-1]
                # '+' & '-' -> '1'
                # '2+' -> '2'
                + {
                    '-': '1',
                    '+': '1'
                }.get(charge, charge[:-1])
            )

        else: # {Ag}
            pass

    return notation, charge


class Ion:
    """Classe de base pour les ions (dispatche vers IonMonoAtomique ou IonPolyAtomique)."""
    pass


if not utile.params.calculatrice:

    class Ion:

        def __new__(cls, *args, **kwargs):

            try: return IonMonoAtomique(*args, **kwargs)
            except (exception.ValeurIncorrecte, exception.Instable) as exc_IMA:
                try: return IonPolyAtomique(*args, **kwargs)
                except (exception.ValeurIncorrecte, exception.Instable) as exc_IPA:
                    if (
                        args
                        and isinstance(args[0], str)
                        and args[0].strip().startswith('{')
                    ):
                        raise exc_IPA from None
                    raise exc_IMA from None



class IonMonoAtomique(Ion):

    __slots__ = (
        'categorie',
        'charge',
        'configuration',
        'couches',
        'diff',
        'electron',
        'electronegativite',
        'masse',
        'masse_atomique_relative',
        'neutron',
        'nom',
        'noyau',
        'nucleon',
        'proton',
        'symbole'
    )

    if not utile.params.calculatrice:
        def __new__(cls, *args, **kwargs):
            return object.__new__(cls)

    def __init__(self,
            valeur:Union[int, str, objets.Atome],
            *,
            neutron:Optional[int] = None,
            charge:Optional[int] = None
        ) -> None:

        if isinstance(valeur, str):
            valeur, charge = decode_notation(valeur, charge)

        utile.get_info(self, valeur)

        if self.symbole in (
            'He', 'Ne', 'Ar', 'Kr', 'Xe', 'Rn'
        ):
            raise exception.ValeurIncorrecte(
                "Un gaz noble ne peut pas devenir un ion monoatomique."
            )

        if charge:

            if charge < 0:
                self.charge = '-'
                self.couches[-1] += abs(charge)

            elif charge > 0:
                self.charge = '+'
                self.couches[-1] -= abs(charge)

                if self.couches[-1] < 1:
                    self.couches[-2] -= abs(self.couches[-1])
                del self.couches[-1]

            self.electron = self.proton - charge

        else:

            drn_couche = self.couches[-1]

            if 0 < drn_couche < 5:
                self.electron = self.proton - drn_couche
                self.charge = '+'
                del self.couches[-1]

            elif 4 < drn_couche < 8:
                self.electron = self.proton + (8 - drn_couche)
                self.charge = '-'
                self.couches[-1] = 8

        self.neutron = (
            neutron if neutron is not None
            else
                round(self.masse_atomique_relative) - self.proton
        )
        self.nucleon = self.proton + self.neutron
        self.diff = abs(self.proton - self.electron)
        self.masse = utile.get_masse(self)
        self.configuration = utile.configuration_electronique(self)
        self.noyau = objets.Noyau(objets.Proton(self.proton), objets.Neutron(self.neutron))

    def __add__(self,
            obj: Union[objets.Proton, objets.Neutron, IonMonoAtomique]
        ) -> Union[Ion, IonPolyAtomique]:

        if isinstance(obj, objets.Proton):
            return Ion(self.proton + obj.valeur)

        elif isinstance(obj, objets.Neutron):
            return Ion(self.proton, neutron = self.neutron + obj.valeur)

        elif isinstance(obj, IonMonoAtomique):
            return IonPolyAtomique([self, obj])

        elif isinstance(obj, objets.Molecule):
            return IonPolyAtomique([self] + obj.atomes)

        elif isinstance(obj, objets.Atome):
            return IonPolyAtomique([self, obj])

        else:
            raise exception.Incompatible(self, obj)

    def __iadd__(self,
            obj: Union[objets.Proton, objets.Neutron, IonMonoAtomique]
        ) -> Union[Ion, IonPolyAtomique]:
        return self + obj

    def __sub__(self,
            obj: Union[objets.Proton, objets.Neutron]
        ) -> Ion:

        if isinstance(obj, objets.Proton):
            return Ion(self.proton - obj.valeur)

        elif isinstance(obj, objets.Neutron):
            return Ion(self.proton, neutron = self.neutron - obj.valeur)

        else:
            raise exception.Incompatible(self, obj)

    def __isub__(self,
            obj: Union[objets.Proton, objets.Neutron]
        ) -> Ion:
        return self - obj

    def __str__(self) -> str:
        str__ = (
            "Ion monoatomique {}".format(self.notation())
            + (
                "\n Elément: {}".format(self.nom)
                if utile.params.nom else ''
            )
            + (
                "\n Catégorie: {}".format(self.categorie)
                if utile.params.categorie else ''
            )
            + (
                "\n Proton(s): {}".format(self.proton)
                if utile.params.proton else ''
            )
            + (
                "\n Neutron(s): {}".format(self.neutron)
                if utile.params.neutron else ''
            )
            + (
                "\n Electron(s): {}".format(self.electron)
                if utile.params.electron else ''
            )
            + (
                "\n Masse: {}".format(self.masse)
                if utile.params.masse else ''
            )
            + (
                "\n Masse atomique relative: {}".format(self.masse_atomique_relative)
                if utile.params.masse_relative else ''
            )
            + (
                "\n Couche électronique: {}".format(self.notation_couche())
                if utile.params.couches else ''
            )
            + (
                "\n Configuration électronique: {}".format(self.notation_configuration())
                if utile.params.configuration else ''
            )
        )

        return utile.affichage.sans_accents(str__)

    def __repr__(self):
        return self.notation_symbole()

    def __hash__(self) -> int:
        return hash(repr(self))

    def __eq__(self, obj: Any) -> bool:
        return repr(self) == repr(obj)

    def notation(self):
        return "{} {}{} Z={} A={}".format(
            self.symbole,
            self.diff,
            self.charge,
            self.proton,
            self.proton + self.neutron
        )

    def notation_symbole(self,
            *args,
            A:bool = True, Z:bool = True, charge:bool = True
        ):

        ouvrant, separateur, fermant = utile.affichage.encadrement(charge)

        return "{}{}{}{}{}{}{}".format(
            ouvrant
            ,
            '' if not A
            else
                utile.affichage.nombre_de_masse(self.proton + self.neutron)
            ,
            '' if not Z else utile.affichage.numero_atomique(self.proton)
            ,
            self.symbole
            ,
            separateur
            ,
            '' if not charge
            else
                '{}{}'.format(
                    utile.affichage.facteur(self.diff),
                    utile.affichage.signe(self.charge)
                )
            ,
            fermant
        )

    notation_couche = utile.notation_couche

    notation_configuration = utile.notation_configuration



class IonPolyAtomique(Ion):

    """Ion composé de plusieurs atomes.

    Si aucune charge n'est fournie, elle est déduite de la somme des charges
    de ses atomes ionisés : par exemple `Ion('O2')` donne `O₂⁴⁻` (2 × O²⁻).
    Pour un résultat exact, indiquer la charge explicitement, par exemple
    `Ion('{CO3 2-}')` ou `charge = -2`.
    """

    __slots__ = (
        'charge',
        'diff',
        'electron',
        'electronegativite',
        'ions',
        'masse',
        'masse_moleculaire_relative',
        'neutron',
        'nucleon',
        'proton'
    )

    if not utile.params.calculatrice:
        def __new__(cls, *args, **kwargs):
            return object.__new__(cls)

    def __init__(self,
            valeur:Union[str, objets.Molecule, List[IonMonoAtomique]],
            *args,
            verif_stable:bool = False,
            charge:Optional[int] = None
        ) -> None:

        notation_initiale = valeur.strip() if isinstance(valeur, str) else None

        if isinstance(valeur, str):
            valeur, charge = decode_notation(valeur, charge)

            if (
                notation_initiale.startswith('{')
                and notation_initiale.endswith('}')
                and charge is None
            ):
                raise exception.ValeurIncorrecte(
                    "Un ion polyatomique doit préciser sa charge,"
                    " par exemple '{CO3 2-}'."
                )

        self.ions = (
            valeur if isinstance(valeur, list)
            else
                [
                    IonMonoAtomique(e)
                    for e in valeur.atomes
                ]
                if isinstance(valeur, objets.Molecule)
                else
                    utile.convertie_notation_vers('ions', valeur)
        )

        if len(self.ions) < 2:
            raise exception.ValeurIncorrecte(
                "Un ion polyatomique doit être composé de plusieurs éléments."
            )

        if verif_stable:
            utile.verif_espece_stable(self.ions)

        self.proton = sum(ion.proton for ion in self.ions)
        self.neutron = sum(ion.neutron for ion in self.ions)
        self.electron = sum(ion.electron for ion in self.ions)

        self.nucleon = self.proton + self.neutron

        self.masse = sum(ion.masse for ion in self.ions)
        self.masse_moleculaire_relative = sum(
            ion.masse_atomique_relative
            for ion in self.ions
        )

        if not charge:
            charge = self.proton - self.electron
        else:
            self.electron -= charge

        self.charge = '?' if not charge else '-' if charge < 0 else '+'

        self.diff = abs(charge)

    def __str__(self) -> str:

        str__ = (
            "Ion polyatomique {}".format(self.notation_symbole())
            + (
                "\n Proton(s): {}".format(self.proton)
                if utile.params.proton else ''
            )
            + (
                "\n Neutron(s): {}".format(self.neutron)
                if utile.params.neutron else ''
            )
            + (
                "\n Electron(s): {}".format(self.electron)
                if utile.params.electron else ''
            )
            + (
                "\n Masse: {}".format(self.masse)
                if utile.params.masse else ''
            )
            + (
                "\n Masse moléculaire relative: {}".format(self.masse_moleculaire_relative)
                if utile.params.masse_relative else ''
            )
        )

        return utile.affichage.sans_accents(str__)

    def __add__(self,
            obj: Union[IonMonoAtomique, IonPolyAtomique]
        ) -> IonPolyAtomique:

        if isinstance(obj, IonPolyAtomique):
            return IonPolyAtomique(self.ions + obj.ions)

        elif isinstance(obj, IonMonoAtomique):
            return IonPolyAtomique(self.ions + [obj])

        elif isinstance(obj, objets.Molecule):
            return IonPolyAtomique(self.ions + obj.atomes)

        elif isinstance(obj, objets.Atome):
            return IonPolyAtomique(self.ions + [obj])

        else:
            raise exception.Incompatible(self, obj)

    def __iadd__(self,
            obj: Union[IonMonoAtomique, IonPolyAtomique]
        ) -> IonPolyAtomique:
        return self + obj

    def __sub__(self,
            obj: Union[IonMonoAtomique, IonPolyAtomique]
        ) -> Union[IonMonoAtomique, IonPolyAtomique, None]:

        if isinstance(obj, IonPolyAtomique):

            ions = self.ions[:]
            for ion in obj.ions:
                ions.remove(ion)

            return (
                None if not ions
                else
                    ions[0] if len(ions) == 1
                    else
                        IonPolyAtomique(ions)
            )

        elif isinstance(obj, IonMonoAtomique):

            ions = self.ions[:]
            ions.remove(obj)

            return (
                None if not ions
                else
                    ions[0] if len(ions) == 1
                    else
                        IonPolyAtomique(ions)
            )

        else:
            raise exception.Incompatible(self, obj)

    def __isub__(self,
            obj: Union[IonMonoAtomique, IonPolyAtomique]
        ) -> Union[IonMonoAtomique, IonPolyAtomique, None]:
        return self - obj

    def __repr__(self) -> str:
        return self.notation_symbole()

    def __hash__(self) -> int:
        return hash(repr(self))

    def __eq__(self, obj: Any) -> bool:
        return repr(self) == repr(obj)

    def __iter__(self):
        yield from self.ions

    def notation_symbole(
            self, *args,
            A:bool = True, Z:bool = True, charge:bool = True
        ) -> str:

        ordre = []
        ions = {}

        for ion in self.ions:
            ion = ion.notation_symbole(A=False, Z=False, charge=False)
            if ion not in ions:
                # L'ordre d'affichage ne doit pas dependre de l'ordre
                #  d'iteration du dictionnaire (different sur MicroPython).
                ordre.append(ion)
                ions[ion] = 0
            ions[ion] += 1

        ouvrant, separateur, fermant = utile.affichage.encadrement(charge)

        return '{}{}{}{}{}'.format(
            ouvrant
            ,
            ''.join(
                '{}{}'.format(ion, utile.affichage.nombre_indice(ions[ion]))
                for ion in ordre
            )
            ,
            separateur
            ,
            '' if not charge or self.charge not in ('-', '+')
            else
                '{}{}'.format(
                    utile.affichage.facteur(self.diff),
                    utile.affichage.signe(self.charge)
                )
            ,
            fermant
        )



if utile.params.calculatrice:

    def Ion(*args, **kwargs):

        try: return IonMonoAtomique(*args, **kwargs)
        except (exception.ValeurIncorrecte, exception.Instable) as exc_IMA:
            try: return IonPolyAtomique(*args, **kwargs)
            except (exception.ValeurIncorrecte, exception.Instable) as exc_IPA:
                if (
                    args
                    and isinstance(args[0], str)
                    and args[0].strip().startswith('{')
                ):
                    raise exc_IPA from None
                raise exc_IMA from None
