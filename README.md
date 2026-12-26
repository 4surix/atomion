# Atomion

[![No AI](https://www.aihonestybadge.com/badges/no-ai-small.svg)](https://www.aihonestybadge.com)
[![CI](https://github.com/4surix/atomion/actions/workflows/ci.yml/badge.svg)](https://github.com/4surix/atomion/actions/workflows/ci.yml)
[![GitHub issues](https://img.shields.io/github/issues/4surix/atomion)](https://github.com/4surix/atomion/issues)

<br/>

[![PyPI](https://img.shields.io/pypi/v/atomion)](https://pypi.org/project/atomion/)
[![Download](https://img.shields.io/pypi/dm/atomion)](https://pypi.org/project/atomion/)
[![Licence](https://img.shields.io/badge/licence-AGPL--3.0--or--later-blue)](LICENSE)
![Version python](https://img.shields.io/pypi/pyversions/atomion)
![Version micropython](https://img.shields.io/badge/micropython-1.9.4-blue)

---

[Prochaines versions](#prochaines-versions) • [Installation](#installation) • [Contribuer](#contribuer) • [Licence](#licence)

---

**Bibliothèque Python pure permettant de manipuler des atomes, ions, molécules et réactions chimiques de manière intuitive, aussi bien sur ordinateur que sur calculatrice.**

- **Syntaxe naturelle** : instanciez un atome, un ion ou une équation en une seule ligne (`H + Cl -> HCl`), presque comme sur papier.
- **Légèreté** : 100 % Python pur, sans dépendance lourde (`numpy`, `scipy` ou `pandas`).
- **Compatibilité** : fonctionne sur ordinateur, dans le navigateur (Pyodide / JupyterLite), sur Raspberry Pi et sur calculatrice via **MicroPython 1.9.4**.
- **Rendu scientifique riche** : affichage clair en console (configuration électronique, formules avec indices/exposants) _(et futur intégration Jupyter via `_repr_html_()`)_.
- **Approche pédagogique** : équilibrage automatique (équations, oxydo-réduction, acido-basique) et messages d'erreur explicites en français.

```python
from atomion import *

eau = Molecule('H2O')
equation = Equation('H2 + O2 -> H2O')
equation.equilibrer()
print(equation)  # 2 H₂ + O₂ -> 2 H₂O
```

<details>
   <summary>Afficher l'aperçu détaillé des fonctionnalités</summary>

   ```python
   from atomion import *

   oxygene = Atome('O') # Avec symbole
   hydrogene = Atome(1) # Avec nombre proton

   chlorure = Ion('Cl')
   # Ou
   chlorure = IonMonoAtomique('Cl')

   carbonate = Ion('CO3')
   # Ou
   carbonate = Ion('{CO3 2-}')
   # Ou
   carbonate = IonPolyAtomique('CO3')

   eau = hydrogene * 2 + oxygene
   # Ou
   eau = Molecule('H2O')

   from atomion.raccourcis import *

   eau = H * 2 + O
   # Ou
   eau = H2O

   # Quark
   proton = QUp('R') + QDown('B') + QUp('V')
   neutron = QUp('R') + QDown('B') + QDown('V')

   # Fusion
   noyauH = Noyau(Proton(1), Neutron(1))
   noyauHe, *particules = noyauH << noyauH
   atomeHe = noyauHe + Electron(2)

   equation = DemiEquation('Cl2', '{Cl -}')
   equation.equilibrer()
   equation == 'Cl₂ + 2 e⁻ -> 2 Cl⁻'

   equation = Equation('H2 + O2 -> H2O')
   equation.equilibrer()
   equation == '2 H₂ + O₂ -> 2 H₂O'

   reaction = Reaction(
      equation = equation,
      quantites_reactifs = {H2: 1.6, O2: 1.3}
   )
   reaction.final() == {H2: 0, O2: 0.5, H2O: 1.6}

   oxydoR = OxydoReduction(
      Ion('{Cr2O7 2-}'),
      Atome('Fe')
   )
   oxydoR.don == 'Fe -> Fe²⁺ + 2 e⁻'
   oxydoR.gain == 'Cr₂O₇²⁻ + 14 H⁺ + 6 e⁻ -> 2 Cr³⁺ + 7 H₂O'

   reaction = AcidoBasique('{C3H5O2 -}', '{H3O +}')
   reaction.gain == 'C₃H₅O₂⁻ + H⁺ -> C₃H₆O₂'
   reaction.don ==  'H₃O⁺ -> H₂O + H⁺'
   reaction.equation == 'H₃O⁺ + C₃H₅O₂⁻ -> H₂O + C₃H₆O₂'

   ### Affichage
   # Le rendu des notations suit l'environnement : `¹²₆C`, `H₂O`, `Cl⁻` sur ordinateur, `C`, `H2O`, `{Cl 1-}` sur calculatrice. Il peut être forcé à tout moment.

   params.config(affichage = 'ascii')    # notation calculatrice
   params.config(affichage = 'unicode')  # notation scientifique

   ### Tableau d'avancement
   # `Reaction.tableau_avancement()` génère le tableau d'avancement complet (états initial, intermédiaire et final), avec `x_max()` et le réactif limitant.

   equation = Equation('H2 + O2 -> H2O')
   reaction = Reaction(
      equation=equation,
      quantites_reactifs={Molecule('H2'): 1.6, Molecule('O2'): 1.3}
   )
   print(reaction.tableau_avancement())
   print(reaction.x_max())

   ### Mode pas-à-pas
   # Les étapes d'équilibrage peuvent être affichées avec `afficher=True` sur `Equation.equilibrer()`, `AcidoBasique` et `OxydoReduction`.

   Equation('H2 + O2 -> H2O').equilibrer(afficher=True)
   OxydoReduction('MnO2', 'Ag', afficher=True)

   ### Grandeurs physiques
   # Le module `physique` fournit les calculs de masse molaire, quantité de matière, concentrations, pH et énergie nucléaire.

   masse_molaire(Molecule('H2O'))                # g/mol
   quantite_matiere(18.0, 18.015)                # mol
   concentration_massique(5.85, 1.0)             # g/L
   concentration_molaire(0.1, 0.5)               # mol/L
   pH(0.01)                                      # acide fort
   pH(0.1, pKa=4.75)                             # acide faible
   pH_tampon(4.75, 0.1, 0.1)                     # solution tampon
   energie_nucleaire(1e-27)                      # J

   ### Déduction automatique des couples

   nombre_oxydation(Ion('{Cr2O7 2-}'), 'Cr')     # 6
   role_oxydation(Ion('{Cr2O7 2-}'))             # 'oxydant'
   bornes_oxydation('Mn')                        # bornes d'oxydation stables

   AcidoBasique('{CN -}', '{H3O +}')
   OxydoReduction('{MnO4 -}', '{Fe 2+}')
  ```
</details>

> _**Vous trouverez un dossier [`exemples`](https://github.com/4surix/atomion/blob/master/exemples) avec les diverses fonctionnalités.**_


## Prochaines versions

[![GitHub issues](https://img.shields.io/github/milestones/progress-percent/4surix/atomion/2)](https://github.com/4surix/atomion/milestone/2)

- [ ] **Respecter la réalité physique** : rendre `Noyau`, `Atome`, `Ion` et `Molecule` physiquement cohérents et immuables.
  - [ ] Renforcer l'objet `Noyau` (`Z` et `N` stockés, `A` calculé, vraie notation isotopique, masse et défaut de masse).
  - [ ] Stabiliser l'identité physique des atomes et ions (`isotope=`, `neutron=`, orbitales `4s` avant `3d`, masses avec électrons, `__eq__`/`__hash__` indépendants de l'affichage).
  - [ ] Refonder `Molecule` et `IonPolyAtomique` autour d'un socle commun `_EspecePolyAtomique` immuable.
  - [ ] Coupler `Equation` à la conservation stricte de `Z`, `N` (isotopes) et de la charge.
  - [ ] Introduire des exceptions pédagogiques (`AtomionError`) rétrocompatibles avec des messages d'aide en français.
- [ ] **Graphe de liaisons léger** :
  - [ ] Représentation interne compacte et canonique (tuples normalisés, ordre aromatique `15` exposé en `1.5`, signature Weisfeiler-Lehman 1D) sans instancier d'objet `Electron` par électron de valence.
  - [ ] Modèle de Lewis : suivi des valences libres, doublets non liants, liaisons datives et vérification des charges formelles.
  - [ ] Étiquettes chimiques déterministes (`C1`, `O1`, `H1`, ...), vue d'adjacence `schema()`, assemblage via `SiteLiaison` éphémère, `substituer()` et moteur `completer_H`.
  - [ ] Table compacte de topologies courantes pour MicroPython et erreur explicite sur les formules brutes ambiguës (ex. : `C2H6O`).

[![GitHub issues](https://img.shields.io/github/milestones/progress-percent/4surix/atomion/3)](https://github.com/4surix/atomion/milestone/3)

- [ ] **Propriétés physiques étendues** : tables compactes chargées paresseusement (énergies d'ionisation, affinité électronique, rayons atomiques/covalents, états d'oxydation, moments dipolaires).
- [ ] **Analyse structurale sur le graphe** :
  - [ ] Déterminer la labilité réelle des hydrogènes selon l'atome porteur (`O`, `N`, `S`, halogène, `C`).
  - [ ] Détecter de façon fiable les motifs fonctionnels (`-COOH`, `-SH`, phénol, amines 1/2/3, alcool, aldéhyde, cétone, ester, amide).
  - [ ] Alimenter les détections acido-basique et redox (priorité au graphe, fallback heuristique marqué en vue d'un retrait en v1.12).
- [ ] **Parseur semi-développé & sous-ensemble SMILES** : support des formules semi-développées dans `Molecule(...)`/`Ion(...)` (`CH3-CH2-OH`, `CH3-C(=O)-OH`, `c1ccccc1`, marqueurs de cycle `1` à `9`, complétion automatique des `H`).
- [ ] **Chimie organique** : nomenclature [IUPAC](https://fr.wikipedia.org/wiki/Nomenclature_de_l%27UICPA) des molécules linéaires simples (dont amines primaires simples), affichage des formules semi-développées en ASCII (ex. : `CH3-CH2-CH2-OH` $\rightarrow$ *propan-1-ol*) et conversion inverse sur les linéaires mono-fonctionnelles et cycles simples tabulés.
- [ ] **Réactions globales des polyacides/polybases** : ajout de l'option explicite `total=False|True` dans `AcidoBasique` (ex. : neutralisation totale de `H3PO4` ou `H2SO4`).

[![GitHub issues](https://img.shields.io/github/milestones/progress-percent/4surix/atomion/4)](https://github.com/4surix/atomion/milestone/4)

- [ ] **Nettoyage de `couples.py`** : retrait propre des heuristiques historiques restantes marquées en v1.11.
- [ ] **Chimie organique avancée** : stéréochimie, nomenclature systématique des cycles, esters/amides IUPAC, cycles complexes, mécanismes réactionnels.
- [ ] Simulation quantique ou thermodynamique avancée.
- [ ] **Physique nucléaire** :
  - **Fusion (`<<`)** : calcul d'énergie libérée et vérification de stabilité du noyau produit.
  - **Fission (`>>`)** : implémentation complète avec [lois de Soddy](https://fr.wikipedia.org/wiki/Loi_de_Soddy) et bilan énergétique.
  - **Radioactivité ($\alpha$, $\beta^+$, $\beta^-$, $\gamma$)** : désintégrations et énergie associée.
- [ ] **Assistant interactif calculatrice** : menu guidé (`atomion.menu` / `assistant()`) pour utiliser la bibliothèque sans connaître la syntaxe par cœur.
- [ ] **Internationalisation (i18n)** : code et documentation en anglais. Traductions françaises disponibles pour l'affichage, la documentation et l'usage utilisateur, mais le code fonctionne indépendamment de leur existence.


## Installation

### Prérequis

1. **Ouvrez un terminal (invite de commande).**
   <details>
     <summary>Comment faire selon votre système ?</summary>

   - **Windows :** appuyez sur `Windows` + `R`, tapez `cmd` (ou `powershell`), puis validez avec `Entrée`.
   - **macOS :** appuyez sur `Cmd` + `Espace` pour ouvrir Spotlight, tapez `Terminal`, puis validez avec `Entrée`.
   - **Linux :** appuyez sur `Ctrl` + `Alt` + `T` ou ouvrez l'application *Terminal* depuis le menu de vos applications.
   </details>

2. **Vérifiez que Python `>= 3.9` est installé.**
   <details>
     <summary>Comment vérifier ?</summary>

   Exécutez `python --version` (ou `python3 --version` sur macOS et Linux). La version affichée doit être supérieure ou égale à `3.9`.  
   Si ce n'est pas le cas, [téléchargez et installez Python](https://www.python.org/downloads/) (version 3.9 ou plus récente).
   </details>

3. **Vérifiez que `pip` est à jour.**
   <details>
     <summary>Comment vérifier ?</summary>

   Exécutez `pip --version` (ou `python -m pip --version`). La version affichée doit être supérieure ou égale à `20.0.0`.  
   Pour mettre `pip` à jour, exécutez :
   ```sh
   python -m pip install --upgrade pip
   ```
   </details>

### Sur ordinateur

1. Installez le paquet :
   ```sh
   pip install atomion
   ```
2. Pour mettre à jour le module lors d'une nouvelle version :
   ```sh
   pip install --upgrade atomion
   ```
3. Ensuite créez un nouveau fichier, importez le module, et amusez vous !
   ```python
   from atomion import *

   print(Atome('C') + Molecule('O2'))
   ```

### Sur calculatrice

Atomion est compatible avec **MicroPython 1.9.4**, utilisé sur de nombreuses calculatrices graphiques (NumWorks, TI, Casio, etc.).

1. Installez les dépendances nécessaires à la génération du fichier unique :
   ```sh
   pip install "atomion[calc]"
   ```
2. Générez le fichier autonome `atomion.py` dans la langue souhaitée :
   ```sh
   python3 -m mk_file_calculatrice --lang fr
   # Ou en anglais :
   python3 -m mk_file_calculatrice --lang en
   ```
3. Branchez votre calculatrice à votre ordinateur et copiez-y le fichier `atomion.py` généré.
4. Débranchez votre calculatrice en toute sécurité, importez `atomion` et amusez-vous !

> **Besoin d'aide ?** Si vous rencontrez un problème, consultez les [issues existantes](https://github.com/4surix/atomion/issues) ou ouvrez-en une nouvelle.

## Contribuer

```bash
# Cloner
git clone https://github.com/4surix/atomion.git
cd atomion

# Installer en mode dev
pip install -e ".[dev]"

# Lancer les tests
python -m unittest discover -s tests

# Lint
ruff check .
```

## Licence

Ce projet est distribué sous **GNU Affero General Public License v3.0 ou ultérieure** (`AGPL-3.0-or-later`).

- Texte complet : [`LICENSE`](LICENSE) - [gnu.org](https://www.gnu.org/licenses/agpl-3.0.html)
- Vous pouvez utiliser, étudier, modifier et redistribuer atomion, y compris à des fins commerciales.
- En contrepartie : tout dérivé distribué ou exposé via un réseau (site web, API, SaaS) doit rester sous AGPL et fournir son code source à ses utilisateurs.
- La mention de copyright et la licence doivent être conservées (pas de réappropriation).

Copyright (C) 2026 Asurix.
