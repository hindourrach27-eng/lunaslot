# LunaSlot — Démarche du projet, de A à Z

> **Projet :** Conception et développement d'une plateforme web d'allocation de créneaux médicaux
> **Sujet d'origine (n° 3) :** Gestion des rendez-vous d'un cabinet médical — acteurs : patient, secrétaire, médecin — processus clé : *prise de rendez-vous → créneau libre ? → confirmé → consultation*
>
> Ce document explique **comment** le projet a été construit, **dans quel ordre** et **pourquoi** chaque choix a été fait.
> Le `README.md` décrit le résultat final ; ce document raconte la démarche, pour qu'une autre personne (binôme, enseignant) puisse tout comprendre et défendre le projet.

---

## Sommaire

1. [Méthode de travail](#1-méthode-de-travail)
2. [Étape 1 — Analyse du besoin](#2-étape-1--analyse-du-besoin)
3. [Étape 2 — Conception UML](#3-étape-2--conception-uml)
4. [Étape 3 — Maquettes Figma](#4-étape-3--maquettes-figma)
5. [Étape 4 — Conception technique](#5-étape-4--conception-technique)
6. [Étape 5 — Back-end FastAPI](#6-étape-5--back-end-fastapi)
7. [Étape 6 — Front-end React](#7-étape-6--front-end-react)
8. [Étape 7 — Git, README et GitHub](#8-étape-7--git-readme-et-github)
9. [Étape 8 — Design patterns (refactorisation)](#9-étape-8--design-patterns-refactorisation)
10. [Tableau récapitulatif des choix](#10-tableau-récapitulatif-des-choix)
11. [Scénario de démonstration](#11-scénario-de-démonstration)
12. [Questions probables en soutenance](#12-questions-probables-en-soutenance)
13. [Limites et perspectives](#13-limites-et-perspectives)

---

## 1. Méthode de travail

L'objectif principal du projet est **la conception**. Nous avons donc suivi une démarche où **la conception précède toujours le code** :

```
Analyse du besoin → Diagrammes UML → Maquettes Figma → Conception technique → Back-end → Front-end → Tests → Design patterns → GitHub
```

Chaque étape a été **validée avant de passer à la suivante**. Quand une décision changeait le besoin, on revenait d'abord sur la conception, puis seulement sur le code.

Le code a été produit avec un **assistant IA (GitHub Copilot, mode Agent)**, guidé par un **document de conception** (`CLAUDE.md`, à la racine du projet). Ce document contient toutes les règles, classes, routes et choix validés ; l'assistant avait pour consigne de le suivre strictement et de ne rien ajouter. Ainsi, le code est la **traduction fidèle** de nos diagrammes.

---

## 2. Étape 1 — Analyse du besoin

### 2.1 Contexte

Un cabinet médical avec **plusieurs médecins** remplace son agenda papier par une application web : les patients réservent en ligne, la secrétaire gère le planning, le médecin suit ses consultations.

### 2.2 Acteurs et fonctionnalités

| Acteur | Ce qu'il peut faire |
|---|---|
| **Patient** | S'inscrire, se connecter, consulter les créneaux libres d'un médecin, prendre un rendez-vous, consulter ses rendez-vous, annuler un rendez-vous |
| **Secrétaire** | Gérer les créneaux (ouvrir, bloquer, débloquer), prendre un rendez-vous pour un patient qui appelle, enregistrer un nouveau patient sans compte, déplacer, annuler, marquer un patient absent, consulter le planning du cabinet |
| **Médecin** | Consulter son planning, réaliser une consultation (compte rendu), consulter l'historique d'un patient |

### 2.3 Règles de gestion

| Code | Règle |
|---|---|
| **RG1** | Un créneau dure 30 minutes (09:00–12:00 et 14:00–18:00, du lundi au vendredi). |
| **RG2** | Un créneau ne peut avoir qu'un seul rendez-vous actif (CONFIRMÉ). |
| **RG3** | Le rendez-vous est confirmé automatiquement si le créneau est encore libre au moment de la réservation ; sinon, le patient doit en choisir un autre. |
| **RG4** | Le patient peut annuler jusqu'à 24 h avant ; après, seule la secrétaire peut annuler. |
| **RG5** | Le médecin ne peut réaliser une consultation que pour un rendez-vous confirmé, le jour du rendez-vous. |
| **RG6** | Si le patient ne vient pas, la secrétaire marque le rendez-vous « Absent » (une fois l'heure commencée). |
| **RG7** | Une consultation correspond à un seul rendez-vous. |
| **RG8** | Chaque créneau appartient à un seul médecin. |
| **RG9** | Un médecin ne voit que ses propres rendez-vous et l'historique de ses propres patients. |

### 2.4 Cycle de vie d'un rendez-vous

- **Confirmé → Terminé** (consultation réalisée)
- **Confirmé → Annulé** (le créneau redevient libre)
- **Confirmé → Absent** (le patient n'est pas venu)

### 2.5 Décisions importantes de cette étape

**Confirmation automatique au lieu d'une validation par la secrétaire.**
Une première version prévoyait que la secrétaire valide chaque demande. Nous l'avons abandonnée : si le patient ne voit que des créneaux libres, une validation humaine ajoute une étape, un état (« Demandé ») et des écrans, sans réelle valeur. La vérification « créneau libre ? » du processus clé est faite **par le système**, au moment de la réservation, car un autre patient a pu réserver le même créneau entre-temps.

**Plusieurs médecins au lieu d'un seul.**
Plus réaliste, et cela enrichit le diagramme de classes (relation Médecin–Créneau, spécialité) pour très peu de complexité en plus (le patient choisit d'abord un médecin).

**Pas de gestion du personnel dans l'application.**
Les comptes des médecins et de la secrétaire sont créés par l'administrateur à l'installation (script de données). La gestion du personnel est hors du périmètre, centré sur l'allocation des créneaux ; c'est une perspective d'évolution.

**Pas de fonctionnalités supplémentaires.**
Nous avons volontairement écarté les rappels par e-mail, la liste d'attente ou les paiements, pour rester fidèles au sujet et maîtriser la totalité du projet.

**Titre du projet.**
Le titre a été choisi pour refléter le cœur du projet (l'allocation des créneaux), qui le distingue d'un sujet plus général de « gestion de cabinet médical ».

---

## 3. Étape 2 — Conception UML

Tous les diagrammes sont dans le dossier `docs/`, en image (`.png`) et en source PlantUML (`.puml`, modifiable).

### 3.1 Diagramme de cas d'utilisation (`cas_utilisation.png`)

Il montre **qui fait quoi**.
- **«include»** = étape obligatoire. *Prendre un rendez-vous* inclut toujours *Consulter les créneaux libres* et *Vérifier la disponibilité du créneau* (le « créneau libre ? » du sujet). *Déplacer* inclut aussi la vérification.
- **«extend»** = étape facultative. *Enregistrer un nouveau patient* n'arrive que si la secrétaire prend un rendez-vous pour quelqu'un sans compte ; *Consulter l'historique* peut se faire pendant une consultation.
- *Prendre* et *Annuler un rendez-vous* sont partagés entre le patient (en ligne) et la secrétaire (par téléphone).
- L'authentification est indiquée par une **note** plutôt que par un cas d'utilisation : ce n'est pas un objectif métier, et la relier aux trois acteurs rendait le diagramme illisible.

### 3.2 Descriptions textuelles des cas principaux

**Cas 1 — Prendre un rendez-vous**
- Acteurs : Patient (principal), Secrétaire. Précondition : authentifié. Postcondition : un rendez-vous CONFIRMÉ existe, le créneau n'est plus libre.
- Scénario nominal : 1. choisir un médecin ; 2. le système affiche ses créneaux libres ; 3. choisir un créneau et saisir le motif ; 4. le système vérifie que le créneau est toujours libre ; 5. le système crée le rendez-vous CONFIRMÉ ; 6. confirmation affichée.
- Alternatifs : 4a créneau pris entre-temps → message et retour à l'étape 2 ; 2a aucun créneau → choisir un autre médecin ; 1a la secrétaire cherche d'abord le patient (ou l'enregistre).
- Règles : RG2, RG3, RG8.

**Cas 2 — Annuler un rendez-vous**
- Précondition : rendez-vous CONFIRMÉ. Postcondition : ANNULÉ, créneau libéré.
- Scénario nominal : afficher ses rendez-vous → sélectionner → le système vérifie le délai de 24 h → confirmation → annulation.
- Alternatifs : moins de 24 h → refus, appeler le cabinet ; la secrétaire n'a pas de limite.
- Règle : RG4.

**Cas 3 — Réaliser une consultation**
- Acteur : Médecin. Précondition : rendez-vous CONFIRMÉ du jour. Postcondition : consultation enregistrée, rendez-vous TERMINÉ.
- Scénario nominal : planning du jour → sélectionner le patient → fiche → saisir diagnostic, prescription, observations → valider.
- Alternatifs : consulter l'historique avant de saisir ; patient absent → marqué « Absent » par la secrétaire ; rendez-vous d'un autre médecin → accès refusé.
- Règles : RG5, RG6, RG7, RG9.

### 3.3 Diagramme d'activité (`activite.png`)

Il représente le **processus clé** de bout en bout, avec 4 couloirs (Patient, Système, Secrétaire, Médecin) :
choix du médecin (boucle si aucun créneau) → choix du créneau → **« Créneau libre ? »** (boucle si déjà réservé) → création du rendez-vous confirmé → le jour J, patient présent ? (sinon « Absent ») → consultation (historique si besoin) → compte rendu → rendez-vous « Terminé ».

### 3.4 Diagramme de séquence (`sequence_prise_rdv.png`)

Il détaille **« Prendre un rendez-vous »** avec la notation boundary / control / entity :
`Patient` → `Interface web` (boundary, la future page React) → `ServiceRendezVous` (control, la logique métier dans FastAPI) → `Créneau` et `RendezVous` (entity, les données).
Le cadre **alt** montre les deux issues : créneau libre (création, `reserver()`, confirmation) ou créneau déjà réservé (erreur, liste mise à jour).
Les messages envoyés aux entités (`estLibre()`, `reserver()`, `rechercherLibres()`) deviennent des **méthodes** du diagramme de classes : c'est ce qui assure la cohérence entre les diagrammes.

### 3.5 Diagramme de classes (`classes.png`)

- `Utilisateur` est **abstraite** ; `Patient`, `Secretaire` et `Medecin` en **héritent**.
- `Creneau` (date, heures, `estReserve`, `estBloque`) avec `estLibre()`, `reserver()`, `liberer()`, `bloquer()` et la méthode **statique** `rechercherLibres()`.
- `RendezVous` (motif, date de création, statut) avec `annuler()`, `terminer()`, `marquerAbsent()`, `estAnnulableParPatient()`.
- `StatutRDV` : énumération CONFIRME, TERMINE, ANNULE, ABSENT.
- `Consultation` (diagnostic, prescription, observations).
- `ServiceRendezVous` «control» : la logique du diagramme de séquence.
- Multiplicités : un médecin possède 0..* créneaux (RG8) ; un patient prend 0..* rendez-vous ; un créneau concerne 0..* rendez-vous (historique) mais **un seul actif** (RG2, note) ; un rendez-vous donne lieu à 0..1 consultation, en **composition** (RG7).

---

## 4. Étape 3 — Maquettes Figma

**Pourquoi Figma ?** Dessiner les écrans avant de coder (conception de l'interface), avoir un modèle exact pour le front-end, et apprendre un outil professionnel.

**Charte graphique LunaSlot :** bleu marine `#1B365D`, bleu d'accent `#4F8FD6` (survol `#3B78BF`), fond `#F7F9FC`, zones teintées `#EAF1FA`, texte `#1F2937` / `#6B7280`, statuts colorés (Confirmé vert, Terminé gris, Annulé rouge, Absent orange), police Inter, coins arrondis.

**Écrans** (chacun correspond à un ou plusieurs cas d'utilisation) : connexion, inscription, accueil patient, prendre un rendez-vous (3 étapes), mes rendez-vous, planning du cabinet (jour / semaine), gestion des créneaux, nouveau rendez-vous secrétaire (4 étapes).

**Comment :** avec **Figma Make** (l'IA de Figma), à partir de prompts détaillés décrivant la charte et chaque écran, puis plusieurs séries de corrections pour rester fidèles à la conception (par exemple : écran de connexion commun aux 3 acteurs, suppression des mentions d'e-mails et de rappels qui n'existent pas dans notre conception, démonstration du cas « créneau déjà réservé »).

**Point important :** Figma Make génère une vraie application **React + Vite + TypeScript + Tailwind CSS**. Ce code a servi de base au front-end (voir étape 6). L'espace médecin, sans maquette, a été créé ensuite en réutilisant exactement les mêmes composants et le même style.

---

## 5. Étape 4 — Conception technique

### 5.1 Architecture (`architecture.png`)

Architecture **client / serveur avec une API REST** (et non MVC / MVT, qui concernent les applications où le serveur génère les pages HTML) :

```
Navigateur (React)  ──HTTP / JSON──▶  FastAPI  ──SQL──▶  SQLite
```

Le back-end est organisé **en couches** :
- **routes** : reçoivent les requêtes, vérifient le rôle, n'ont aucune règle métier ;
- **schemas** (Pydantic) : valident les données entrantes et sortantes ;
- **services** : contiennent **toutes les règles de gestion** (RG1 à RG9) ;
- **models** (SQLAlchemy) : les classes UML traduites en tables ;
- **securite** : mots de passe hachés (bcrypt) et jetons JWT.

### 5.2 Base de données (`base_de_donnees.png`)

Tirée directement du diagramme de classes : tables `utilisateurs`, `patients`, `medecins`, `creneaux`, `rendez_vous`, `consultations`.
- **Héritage** : `patients` et `medecins` ont un `id` qui est à la fois clé primaire et clé étrangère vers `utilisateurs` ; la secrétaire n'a pas de table propre (aucun attribut spécifique), la colonne `role` suffit.
- **Index unique partiel** sur `rendez_vous` : `UNIQUE (creneau_id) WHERE statut = 'CONFIRME'`. C'est la **garantie technique de la RG2** : même si deux patients cliquent exactement en même temps, la base accepte le premier et refuse le second. Les rendez-vous annulés restent dans l'historique sans bloquer le créneau.
- `consultations.rendez_vous_id` est UNIQUE → au plus une consultation par rendez-vous (RG7).

### 5.3 Routes de l'API

Préfixe `/api`, regroupées par thème (authentification, médecins, rendez-vous, planning et créneaux, patients, médecin, consultations). La liste complète est dans `CLAUDE.md` (section 6) et visible dans Swagger (`http://127.0.0.1:8000/docs`).
Codes d'erreur : 400 règle non respectée, 401 non connecté, 403 rôle non autorisé, 404 introuvable, **409 conflit** (créneau déjà pris).

### 5.4 Le document de conception (`CLAUDE.md`)

Il rassemble toute la conception validée (acteurs, règles, stack, architecture, correspondance UML → code, routes, dossiers, données de démonstration, interface) et les **règles de travail** de l'assistant IA. C'est la référence unique du projet.

---

## 6. Étape 5 — Back-end FastAPI

Réalisé en 3 sous-étapes, chacune vérifiée avant la suivante :

1. **Fondations et modèles** : environnement Python, configuration, base SQLite, modèles SQLAlchemy fidèles au diagramme de classes (héritage, contraintes, index partiel, méthodes métier).
2. **Logique métier et tests** : services (règles RG1 à RG9), schémas Pydantic, sécurité. **Un test automatique par règle de gestion**, nommé d'après la règle (ex. `test_rg2_un_seul_rdv_confirme_par_creneau`).
3. **Routes, données de démonstration et tests d'intégration** : toutes les routes, gestion des erreurs en français, CORS pour React, script `seed.py`, scénario complet testé (le patient réserve, un second patient reçoit 409, le médecin consulte, le rendez-vous passe à Terminé ; un patient reçoit 403 sur une route de secrétaire).

**Résultat : 17 tests réussis** (36 après l'intégration des design patterns, voir l'étape 8). La commande `python -m pytest` (dans `backend/`) prouve en quelques secondes que les règles de la conception sont respectées.

La séquence « Prendre un rendez-vous » est codée exactement comme dans le diagramme : charger le créneau → `est_libre()` ? sinon 409 → créer le rendez-vous CONFIRMÉ → `reserver()` → enregistrer ; si la base refuse (index partiel), même erreur 409.

---

## 7. Étape 6 — Front-end React

1. **Récupération du code Figma** dans `frontend/` ; suppression des fichiers et plugins propres à Figma Make (ils ne fonctionnent que dans Figma).
2. **Espace patient** connecté à l'API : un module client unique (`src/api.ts`) ajoute le jeton JWT à chaque requête et affiche les erreurs de l'API ; toutes les données écrites en dur ont été remplacées par les vraies données ; les pages sont protégées par rôle.
3. **Espace secrétaire** connecté à l'API : planning jour / semaine, déplacer / annuler / marquer absent, gestion des créneaux, nouveau rendez-vous en 4 étapes.
4. **Espace médecin** créé avec les mêmes composants : planning du jour avec compteurs, fiche de consultation, historique du patient, compte rendu.

**Bugs rencontrés et corrigés** (utile pour comprendre la méthode de test) : des écrans affichaient encore des messages de succès statiques de Figma sans appeler l'API ; nous l'avons détecté en vérifiant dans le terminal du back-end qu'aucune requête `POST /api/rendez-vous` n'arrivait. Leçon : **un écran n'est validé que si la requête correspondante arrive au back-end avec le bon code.**

---

## 8. Étape 7 — Git, README et GitHub

- **Git** : un commit après chaque étape validée (back-end + patient, secrétaire, médecin, README), pour pouvoir revenir à une version qui fonctionne.
- **`.gitignore`** : exclut l'environnement Python (`.venv`), `node_modules`, les fichiers `.env` (clé secrète JWT) et la base SQLite.
- **README** : présentation du projet, installation et lancement.
- **GitHub** : publication du dépôt.

---

## 9. Étape 8 — Design patterns (refactorisation)

Le module associe UML et **design patterns**. Après la réalisation de l'application, nous avons intégré 4 patterns du cours par **refactorisation** : le code a été réorganisé **sans ajouter de fonctionnalité ni changer le comportement**.

**Démarche :**
1. **Choix des patterns selon les problèmes réels** de l'application (et non pour « en mettre ») :
   - **Stratégie** : deux règles d'annulation selon le rôle (RG4) → `PolitiqueAnnulation`, `AnnulationPatient`, `AnnulationSecretaire` ;
   - **Factory Method** : création des utilisateurs à plusieurs endroits → `FabriqueUtilisateur.creer(role, donnees)` ;
   - **Décorateur** : filtres combinables sur la liste des créneaux → `ListeCreneauxMedecin` décorée par `SansCreneauxPasses`, `SansCreneauxBloques`, `SansCreneauxReserves` ;
   - **Observateur** : réactions aux changements de statut d'un rendez-vous → `RendezVous` observé par `ObservateurCreneau` (libère / réserve le créneau) et `ObservateurJournal` (écrit l'action dans le journal du back-end).
   - Écartés : **Itérateur** (déjà intégré au langage Python) et **Adaptateur** (il n'aurait isolé qu'une bibliothèque qu'on ne change jamais).
2. **Conception d'abord** : diagramme de classes des patterns (`7_design_patterns.png`, colorés comme dans le cours) et diagramme de séquence de l'annulation (`8_sequence_annulation_patterns.png`), qui montre la Stratégie et l'Observateur collaborer.
3. **Refactorisation pattern par pattern** (dossier `backend/app/patterns/`), avec un commit après chacun.
4. **Un fichier de tests par pattern**, et à chaque étape **tous les anciens tests passent toujours** : c'est la preuve que le comportement n'a pas changé. Résultat final : **36 tests réussis**.

Les explications détaillées (problème, solution, lien avec l'exemple du cours, questions de soutenance) sont dans **`DESIGN_PATTERNS.md`**.

---

## 10. Tableau récapitulatif des choix

| Choix | Alternatives écartées | Justification |
|---|---|---|
| Application **web** | Application de bureau (Tkinter, Swing) | Plus moderne ; chaque acteur y accède depuis un navigateur |
| **FastAPI** (back-end) | Flask, Django | Moderne, recherché ; validation et documentation Swagger automatiques ; nouveauté par rapport aux projets précédents |
| **React** (front-end) | Vue.js, templates HTML | Le plus demandé ; c'est aussi le code généré par Figma Make |
| **Architecture client / serveur REST en couches** | MVC / MVT | Le front-end et le back-end sont séparés ; les règles métier sont isolées dans les services |
| **SQLite** | PostgreSQL | Léger (aucune installation, peu d'espace disque) ; grâce à SQLAlchemy, passer à PostgreSQL ne demande que de changer `DATABASE_URL` |
| **JWT + rôles** | Sessions | Adapté à une API REST ; chaque route vérifie le rôle |
| **Figma** | Aucune maquette | Concevoir l'interface avant de coder ; base du code React |
| **Confirmation automatique** | Validation par la secrétaire | Plus simple, plus logique ; la vérification « créneau libre ? » est faite par le système |
| **Plusieurs médecins** | Un seul médecin | Plus réaliste ; diagramme de classes plus riche |
| **Index unique partiel** | Simple vérification dans le code | Garantit la RG2 même en cas de clics simultanés |
| **Stratégie, Factory Method, Décorateur, Observateur** | Adaptateur, Itérateur | Seuls les patterns qui résolvent un vrai problème de l'application ont été retenus |
| **4 design patterns** (Stratégie, Factory Method, Décorateur, Observateur) | Itérateur, Adaptateur | Chacun répond à un vrai problème de l'application ; les deux autres auraient été artificiels |

---

## 11. Scénario de démonstration

Lancer le back-end puis le front-end (voir README), puis ouvrir `http://127.0.0.1:5173`.
Comptes de démonstration (mot de passe `Demo1234!`) : patient `karim.alaoui@medislot.ma`, secrétaire `nadia.berrada@medislot.ma`, médecin `amina.benali@medislot.ma` (ou les liens « Accès démo »).

1. **Patient** : se connecter → prendre un rendez-vous (médecin → créneau → motif) → le voir dans « Mes rendez-vous » → montrer « Non annulable » pour un rendez-vous à moins de 24 h (RG4).
2. **RG2 en direct** : deux navigateurs, deux patients, le même créneau → le second reçoit « Ce créneau vient d'être réservé » et le créneau devient grisé.
3. **Secrétaire** : planning du cabinet → le rendez-vous apparaît → le déplacer → bloquer un créneau → tenter de bloquer un créneau réservé (refusé) → prendre un rendez-vous pour un patient qui appelle.
4. **Médecin** (un jour ouvré) : planning du jour → commencer la consultation → historique → valider → le rendez-vous passe à « Terminé ».
5. **Design patterns** : en secrétaire, annuler un rendez-vous et montrer la ligne `[LunaSlot] Rendez-vous … ANNULE` dans le terminal du back-end (Observateur).
6. **Preuve technique** : `python -m pytest` dans `backend/` (36 tests réussis) et Swagger sur `http://127.0.0.1:8000/docs`.

> Le week-end, aucun rendez-vous n'existe (RG1) et une consultation est refusée pour un rendez-vous qui n'est pas du jour (RG5) : c'est le comportement attendu.

---

## 12. Questions probables en soutenance

**« Que se passe-t-il si deux patients réservent le même créneau en même temps ? »**
Le service revérifie que le créneau est libre au moment de confirmer (`est_libre()`), et la base de données possède un index unique partiel qui interdit deux rendez-vous CONFIRMÉS sur le même créneau. Le premier est accepté, le second reçoit une erreur 409 et la liste des créneaux est rechargée.

**« Pourquoi la secrétaire ne valide-t-elle pas les rendez-vous ? »**
Le patient ne voit que des créneaux libres ; une validation manuelle n'apporterait rien et ralentirait le processus. La vérification est faite automatiquement par le système (RG3).

**« Comment ajoute-t-on un médecin ? »**
Les comptes du personnel sont créés par l'administrateur à l'installation ; la gestion du personnel est hors du périmètre et figure dans les perspectives.

**« Où sont vos règles de gestion dans le code ? »**
Dans la couche `services` du back-end ; chacune est vérifiée par un test automatique qui porte son nom.

**« Comment passez-vous du diagramme de classes au code ? »**
Chaque classe devient un modèle SQLAlchemy (une table) ; l'héritage devient des tables liées par la clé primaire ; les méthodes (`est_libre`, `reserver`, `annuler`…) gardent leur nom ; les multiplicités deviennent des clés étrangères et des contraintes d'unicité.

**« Pourquoi SQLite et pas PostgreSQL ? »**
Pour la légèreté du poste de développement ; l'ORM SQLAlchemy rend le changement de base trivial (une seule ligne de configuration).

**« Pourquoi pas MVC ? »**
Le serveur ne génère pas de pages HTML : c'est une API REST consommée par React. Le back-end est organisé en couches (routes, services, modèles), ce qui sépare aussi les responsabilités.

**« Quels design patterns utilisez-vous, et pourquoi ? »**
Stratégie, Factory Method, Décorateur et Observateur, chacun pour un problème réel (voir `DESIGN_PATTERNS.md`). Ils ont été intégrés par refactorisation, sans changer le comportement, ce que prouvent les tests.

**« Quels design patterns utilisez-vous, et pourquoi ? »**
Stratégie (politique d'annulation selon le rôle), Factory Method (création des utilisateurs), Décorateur (filtres des créneaux libres) et Observateur (réactions aux changements de statut d'un rendez-vous). Chacun répond à un vrai problème ; ils ont été intégrés par refactorisation, sans changer le comportement, ce que prouvent les tests. Voir `DESIGN_PATTERNS.md`.

**« Comment un créneau redevient-il libre ? »**
Seulement par une annulation : l'ObservateurCreneau le libère. Un créneau passé n'a pas à être libéré : il reste dans l'historique et n'est plus jamais proposé, car seuls les créneaux futurs sont réservables. La secrétaire ouvre les créneaux des semaines suivantes avec « Ouvrir des créneaux ».

**« Comment sécurisez-vous l'application ? »**
Mots de passe hachés avec bcrypt, authentification par jeton JWT, contrôle du rôle sur chaque route (403 sinon), un médecin ne voit que ses données (RG9), le fichier `.env` contenant la clé secrète n'est pas publié.

---

## 13. Limites et perspectives

- **Notification du patient** : grâce au pattern Observateur, il suffirait d'ajouter un nouvel observateur (e-mail, SMS) sans modifier `RendezVous`.
- **Gestion du personnel** (médecins, secrétaires) par un administrateur dans l'application.
- **Liste d'attente** : proposer automatiquement un créneau libéré par une annulation.
- **Durées de consultation variables** selon le motif.
- **Déploiement** en ligne et passage à PostgreSQL.
- **Maquette Figma de l'espace médecin**, pour compléter la conception de l'interface.
- **Tableau de bord statistiques** (taux d'occupation, taux d'absence) pour la secrétaire.
- **Ouverture automatique des créneaux** des semaines à venir.
