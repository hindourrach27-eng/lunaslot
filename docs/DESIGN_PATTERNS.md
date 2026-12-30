# LunaSlot — Design patterns

> Ce document explique les 4 design patterns du cours appliqués dans LunaSlot : **Stratégie**, **Observateur**, **Factory Method** et **Décorateur**.
> Diagrammes : `7_design_patterns.png` (classes) et `8_sequence_annulation_patterns.png` (séquence de l'annulation).

---

## Principe général

Les patterns ont été intégrés par **refactorisation** : le code existant a été réorganisé, **sans ajouter de fonctionnalité ni changer le comportement** de l'application (mêmes écrans, mêmes routes, mêmes règles).

**Preuve :** les tests automatiques existants passent toujours, et chaque pattern a ses propres tests (36 tests au total).

Chaque pattern a été choisi parce qu'il répond à **un vrai problème** de l'application, pas pour « en mettre ».

Tout le code des patterns se trouve dans `backend/app/patterns/`.

| Pattern | Problème résolu | Fichier | Tests |
|---|---|---|---|
| Stratégie | Deux règles d'annulation selon le rôle (RG4) | `strategie_annulation.py` | `test_pattern_strategie.py` |
| Factory Method | Créer le bon type d'utilisateur à plusieurs endroits | `fabrique_utilisateur.py` | `test_pattern_factory.py` |
| Décorateur | Combiner des filtres sur la liste des créneaux | `decorateur_creneaux.py` | `test_pattern_decorateur.py` |
| Observateur | Réagir aux changements de statut d'un rendez-vous | `observateur.py` | `test_pattern_observateur.py` |

---

## 1. Stratégie — la politique d'annulation

**Image simple :** pour aller au travail, on peut prendre la voiture, le bus ou le vélo. Le but est le même, seule la manière change.

**Problème :** annuler un rendez-vous obéit à deux règles différentes (RG4) :
- le **patient** ne peut annuler que **plus de 24 h avant** ;
- la **secrétaire** peut annuler **sans limite**.

Sans pattern, on écrit une condition `si patient… sinon…` au milieu de la logique métier. Ajouter une nouvelle règle (par exemple pour le médecin) obligerait à modifier ce code.

**Solution :**
- une interface **`PolitiqueAnnulation`** avec la méthode `peut_annuler(rdv, maintenant)` ;
- deux stratégies interchangeables : **`AnnulationPatient`** (délai de 24 h) et **`AnnulationSecretaire`** (sans limite) ;
- `ServiceRendezVous` choisit la stratégie selon le rôle (`politique_pour(utilisateur)`) et l'appelle, sans connaître son contenu.

**Lien avec le cours :** `DecMaListeTriee` utilise une `StrategieTri` (`StrategieTriInsertion` ou `StrategieTriEchange`). Ici, `ServiceRendezVous` utilise une `PolitiqueAnnulation`.

**Avantage :** une nouvelle règle d'annulation = une nouvelle classe, sans toucher au service (principe ouvert / fermé).

---

## 2. Factory Method — la création des utilisateurs

**Image simple :** au comptoir, on commande « une boisson chaude », et le serveur prépare un café ou un thé selon ce qu'on demande.

**Problème :** un utilisateur peut être un `Patient`, un `Medecin` ou une `Secretaire`, et il est créé à trois endroits : l'inscription, l'enregistrement d'un patient par la secrétaire, et le script de données de démonstration. Sans pattern, le même code de création est répété à chaque endroit.

**Solution :** une fabrique unique, **`FabriqueUtilisateur.creer(role, donnees)`**, qui :
- crée le bon objet selon le rôle ;
- hache le mot de passe s'il est fourni ;
- vérifie les données obligatoires (spécialité pour un médecin, date de naissance pour un patient) ;
- lève une erreur claire si le rôle est inconnu.

**Lien avec le cours :** `FactoryMaListe.getMaListe(par)` renvoie une `Pile` ou une `File` selon le paramètre. Ici, `FabriqueUtilisateur.creer(role)` renvoie un `Patient`, un `Medecin` ou une `Secretaire`.

**Avantage :** la création est centralisée. Un nouveau type d'utilisateur ne demande de modifier qu'un seul endroit.

---

## 3. Décorateur — les filtres sur la liste des créneaux

**Image simple :** des lunettes de soleil sur des lunettes de vue : chaque couche ajoute un effet, et on peut les combiner.

**Problème :** les **créneaux libres** d'un médecin = tous ses créneaux sur la période, **sans** les créneaux passés, **sans** les bloqués, **sans** les réservés. Sans pattern, tout est mélangé dans une seule grosse requête, difficile à lire et à faire évoluer.

**Solution :**
- une interface **`ListeCreneaux`** avec la méthode `elements()` ;
- **`ListeCreneauxMedecin`** : la liste de base (tous les créneaux du médecin sur la période) ;
- une classe abstraite **`DecorateurListeCreneaux`**, qui contient une autre `ListeCreneaux` ;
- trois décorateurs, chacun retirant une catégorie : **`SansCreneauxPasses`**, **`SansCreneauxBloques`**, **`SansCreneauxReserves`**.

Les créneaux libres sont obtenus en **empilant** les décorateurs :

```
SansCreneauxReserves(
    SansCreneauxBloques(
        SansCreneauxPasses(
            ListeCreneauxMedecin(medecin, debut, fin))))
```

**Lien avec le cours :** `DecoratorMaListe` et ses sous-classes `MaListeSansZero` et `DecMalisteSansDoublons` ajoutent chacune un traitement à `MaListe`. Ici, chaque décorateur ajoute un filtre à la liste des créneaux.

**Avantage :** chaque filtre est petit, indépendant et testable seul. Un nouveau filtre (par exemple « seulement le matin ») = une nouvelle classe, sans modifier les autres.

---

## 4. Observateur — les changements de statut d'un rendez-vous

**Image simple :** quand une chaîne YouTube publie une vidéo, tous ses abonnés sont prévenus automatiquement. La chaîne n'a pas besoin de savoir qui ils sont.

**Problème :** quand un rendez-vous change d'état, d'autres éléments doivent réagir. Par exemple, une annulation doit **libérer le créneau**. Sans pattern, le rendez-vous doit lui-même connaître et appeler tout ce qui doit se passer après lui ; chaque nouvelle réaction oblige à modifier la classe `RendezVous`.

**Solution :**
- `RendezVous` hérite de **`Observe`** (`ajouter_obs`, `supprimer_obs`, `notifier_all_obs`) ;
- à chaque changement, il annonce un **`Evenement`** : `CREE`, `ANNULE`, `DEPLACE`, `TERMINE`, `ABSENT` ;
- ses observateurs (interface **`ObservateurRendezVous`** avec `update(rdv, evenement)`) réagissent :
  - **`ObservateurCreneau`** : libère le créneau à l'annulation ; au déplacement, libère l'ancien et réserve le nouveau ;
  - **`ObservateurJournal`** : écrit l'action dans le journal du back-end, par exemple :
    `[LunaSlot] Rendez-vous 7 ANNULE (patient Karim Alaoui, créneau du 30/10/2026 à 09:30)`

**Lien avec le cours :** `MaListe` hérite de `Observe`, et `SommeListeObs` / `ProduitListeObs` sont prévenus à chaque modification. Ici, `RendezVous` est observé par `ObservateurCreneau` et `ObservateurJournal`.

**Avantage :** on peut ajouter une réaction (par exemple, plus tard, une notification par e-mail au patient) en créant simplement un nouvel observateur, **sans modifier `RendezVous`**.

---

## Les patterns en action : annuler un rendez-vous

Le diagramme `8_sequence_annulation_patterns.png` montre deux patterns qui collaborent :

1. Le patient clique sur « Annuler ».
2. `ServiceRendezVous` choisit la **stratégie** `AnnulationPatient` et lui demande si l'annulation est autorisée (**Stratégie**).
3. Si oui, `RendezVous.annuler()` change le statut et prévient ses observateurs (**Observateur**) :
   - `ObservateurCreneau` libère le créneau ;
   - `ObservateurJournal` écrit l'action dans le journal.
4. Si non (moins de 24 h), le patient reçoit le message d'erreur.

**Démonstration en direct :** connectez-vous en secrétaire, annulez un rendez-vous, et montrez la ligne `[LunaSlot] Rendez-vous … ANNULE` qui apparaît dans le terminal du back-end.

---

## Patterns déjà présents grâce aux outils utilisés

En plus des 4 patterns du cours, le projet utilise naturellement d'autres patterns, apportés par les outils :

- **Façade** : `ServiceRendezVous` offre une interface simple (`prendre_rendez_vous`) qui cache la coordination entre `Creneau` et `RendezVous`.
- **Singleton** : la configuration (`config.py`) et le moteur de base de données (`database.py`) n'existent qu'en une seule instance.
- **Injection de dépendances** : FastAPI fournit aux routes la session de base de données et l'utilisateur connecté (`Depends()`).

---

## Questions probables en soutenance

**« Pourquoi ces 4 patterns et pas les autres du cours ? »**
Parce que ce sont ceux qui répondent à un vrai problème de l'application. L'Itérateur est déjà intégré au langage Python (boucles `for`), et un Adaptateur n'aurait servi qu'à isoler une bibliothèque qu'on ne change jamais : ce serait un pattern artificiel.

**« Les patterns ont-ils changé le fonctionnement de l'application ? »**
Non. C'est une refactorisation : le comportement est identique, ce que prouvent les tests existants, qui passent toujours.

**« Comment prouvez-vous que vos patterns fonctionnent ? »**
Chaque pattern a son fichier de tests (`test_pattern_*.py`). Toute la suite se lance avec `python -m pytest` dans le dossier `backend`.

**« Quel est l'intérêt du Décorateur par rapport à une seule requête ? »**
Chaque filtre est indépendant, lisible et testable seul ; on en ajoute un sans modifier les autres. C'est le principe ouvert / fermé.

**« Quelle différence entre Stratégie et Décorateur ? »**
La Stratégie **remplace** un comportement par un autre (une seule politique d'annulation est utilisée à la fois). Le Décorateur **ajoute** des comportements en les empilant (plusieurs filtres combinés).
