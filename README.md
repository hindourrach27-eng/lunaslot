# LunaSlot

![Logo LunaSlot](./docs/logo_horizontal.png)

## Conception et développement d'une plateforme web d'allocation de créneaux médicaux

LunaSlot est une application web destinée à remplacer l'agenda papier d'un cabinet médical par une plateforme de réservation de créneaux. Elle propose une API REST sécurisée et une interface web permettant de gérer les disponibilités, les rendez-vous et les consultations.

LunaSlot porte le nom de Luna, la chatte de l'autrice, représentée dans le logo.

Le projet s'appuie sur une conception UML validée avant le développement. Le code est organisé en couches afin de séparer l'interface, les routes HTTP, les schémas de données, les services métier et les modèles de base de données.

### Les trois acteurs

- **Patient** : crée son compte, consulte les créneaux disponibles, prend rendez-vous, consulte ses rendez-vous et annule un rendez-vous lorsque le délai le permet.
- **Secrétaire** : gère les créneaux et le planning du cabinet, prend rendez-vous pour un patient, enregistre les patients sans compte, déplace ou annule les rendez-vous et marque les patients absents.
- **Médecin** : consulte son propre planning, réalise les consultations et consulte l'historique des patients qu'il a lui-même suivis.

## Fonctionnalités principales

### Patient

- Inscription et connexion sécurisées.
- Consultation des médecins et des créneaux libres.
- Réservation automatique d'un créneau.
- Consultation des rendez-vous à venir et passés.
- Annulation jusqu'à 24 heures avant le rendez-vous.

### Secrétaire

- Consultation du planning en vue Jour ou Semaine.
- Filtre du planning par médecin.
- Génération de créneaux de 30 minutes.
- Blocage et déblocage des créneaux.
- Recherche et enregistrement de patients sans compte.
- Prise de rendez-vous pour un patient.
- Déplacement et annulation des rendez-vous.
- Marquage d'un patient absent après le début du rendez-vous.

### Médecin

- Consultation de son planning personnel en vue Jour ou Semaine.
- Compteurs des rendez-vous à venir, terminés et absents.
- Consultation de ses cinq prochains rendez-vous après le jour affiché lorsqu'une journée est vide.
- Recherche de ses patients, résumé de leurs rendez-vous et consultation de tous leurs rendez-vous avec lui, avec les comptes rendus terminés.
- Accès aux informations du patient et à son âge.
- Saisie d'un diagnostic, d'une prescription et d'observations.
- Consultation de l'historique réalisé par le médecin connecté.
- Lecture des comptes rendus terminés.

## Règles de gestion

Les règles suivantes sont appliquées par les services métier du back-end.

- **RG1** — Un créneau dure 30 minutes. Les plages horaires sont 09:00–12:00 et 14:00–18:00, du lundi au vendredi.
- **RG2** — Un créneau ne peut avoir qu'un seul rendez-vous actif au statut `CONFIRME`.
- **RG3** — Un rendez-vous est confirmé automatiquement si le créneau est encore libre au moment de la réservation. En cas de réservation concurrente, l'API renvoie une erreur `409` : « Ce créneau vient d'être réservé, veuillez en choisir un autre. »
- **RG4** — Un patient peut annuler son rendez-vous jusqu'à 24 heures avant. Après ce délai, seule la secrétaire peut l'annuler.
- **RG5** — Le médecin ne peut réaliser une consultation que pour un rendez-vous `CONFIRME` et à la date du jour.
- **RG6** — Si le patient ne vient pas, la secrétaire peut marquer le rendez-vous `ABSENT` uniquement après le début de l'heure prévue.
- **RG7** — Une consultation correspond à un seul rendez-vous : un rendez-vous possède zéro ou une consultation.
- **RG8** — Chaque créneau appartient à un seul médecin.
- **RG9** — Un médecin ne voit que ses propres rendez-vous et l'historique des patients pour les consultations qu'il a lui-même réalisées.

Les statuts d'un rendez-vous sont :

```text
CONFIRME → TERMINE
CONFIRME → ANNULE
CONFIRME → ABSENT
```

Le fuseau horaire métier du cabinet est `Africa/Casablanca`.

## Conception UML

Les diagrammes et leurs sources PlantUML sont disponibles dans [`docs/`](./docs/).

### Cas d'utilisation

![Diagramme des cas d'utilisation](./docs/cas_utilisation.png)

Ce diagramme présente les fonctionnalités accessibles aux patients, secrétaires et médecins.

### Diagramme d'activité

![Diagramme d'activité](./docs/activite.png)

Il décrit le déroulement général de la prise de rendez-vous, de la vérification du créneau jusqu'à la confirmation.

### Diagramme de séquence

![Diagramme de séquence de la prise de rendez-vous](./docs/sequence_prise_rdv.png)

Il détaille les échanges entre l'utilisateur, l'interface, l'API, le service métier et la base de données lors d'une réservation.

### Diagramme de classes

![Diagramme de classes](./docs/classes.png)

Il présente les classes métier `Utilisateur`, `Patient`, `Medecin`, `Secretaire`, `Creneau`, `RendezVous` et `Consultation`, ainsi que leurs relations.

### Diagramme d'architecture

![Diagramme d'architecture](./docs/architecture.png)

Il montre l'architecture client / serveur : le navigateur React communique en HTTP/JSON avec FastAPI, qui utilise SQLAlchemy pour accéder à SQLite.

### Schéma de la base de données

![Schéma de la base de données](./docs/base_de_donnees.png)

Il représente les tables, les clés étrangères, les relations et les contraintes principales de la base SQLite.

## Design patterns

Les quatre patterns suivants ont été ajoutés par refactorisation, sans changer les fonctionnalités, les routes de l'API ou le comportement de l'application :

- **Stratégie** : choisit la politique d'annulation adaptée au rôle de l'utilisateur, avec la règle des 24 heures pour le patient.
- **Factory Method** : centralise la création d'un `Patient`, d'un `Medecin` ou d'une `Secretaire`.
- **Décorateur** : compose les filtres qui permettent d'obtenir les créneaux libres d'un médecin.
- **Observateur** : notifie les changements d'un rendez-vous pour libérer ou réserver les créneaux et écrire dans le journal.

### Diagramme des patterns

![Diagramme des design patterns](./docs/7_design_patterns.png)

### Séquence d'annulation avec les patterns

![Séquence d'annulation avec les design patterns](./docs/8_sequence_annulation_patterns.png)

Pour une explication détaillée des choix et de l'implémentation, consulter [`docs/DESIGN_PATTERNS.md`](./docs/DESIGN_PATTERNS.md).

## Stack technique

### Back-end

- **Python 3.11**
- **FastAPI** pour l'API REST et la documentation Swagger
- **SQLAlchemy 2.x** pour l'ORM
- **Pydantic v2** et **pydantic-settings** pour la validation et la configuration
- **SQLite** pour la base de données
- **PyJWT** pour les jetons JWT
- **bcrypt** pour le hachage des mots de passe
- **tzdata** et `zoneinfo` pour le fuseau `Africa/Casablanca`
- **pytest** et `TestClient` pour les tests

### Front-end

- **React**
- **TypeScript**
- **Vite**
- **Tailwind CSS**
- Design initial fourni par **Figma Make**, conservé et connecté à l'API

## Architecture du projet

```text
medislot/
├── CLAUDE.md
├── README.md
├── .env.example
├── .gitignore
├── docs/
│   ├── 01_cas_utilisation.puml
│   ├── 02_activite.puml
│   ├── 03_sequence_prise_rdv.puml
│   ├── 04_classes.puml
│   ├── 05_architecture.puml
│   ├── 06_base_de_donnees.puml
│   └── *.png
├── backend/
│   ├── requirements.txt
│   ├── .env.example
│   ├── seed.py
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── securite.py
│   │   ├── patterns/
│   │   │   ├── strategie_annulation.py
│   │   │   ├── fabrique_utilisateur.py
│   │   │   ├── decorateur_creneaux.py
│   │   │   └── observateur.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── routes/
│   └── tests/
└── frontend/
    ├── package.json
    ├── vite.config.ts
    ├── .env
    ├── src/
    │   ├── App.tsx
    │   ├── api.ts
    │   └── index.css
    └── public/
```

## Installation et lancement sous Windows

Les commandes suivantes sont à exécuter dans PowerShell. Comme le chemin du projet contient un espace, il est placé entre guillemets.

### 1. Préparer le back-end

```powershell
Set-Location "C:\Users\pc\Documents\mes projets\medislot\backend"
& "..\backend\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Si l'environnement virtuel n'existe pas encore :

```powershell
Set-Location "C:\Users\pc\Documents\mes projets\medislot\backend"
py -3.11 -m venv .venv
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
```

### 2. Configurer le back-end

Copier [`.env.example`](./backend/.env.example) en `.env` dans le dossier `backend/`, puis renseigner au minimum `SECRET_KEY`.

```powershell
Copy-Item ".env.example" ".env"
```

La base SQLite est créée dans `backend/medislot.db` au démarrage de l'application.

### 3. Charger les données de démonstration

Le script ne remplace jamais automatiquement une base déjà utilisée. S'il détecte des
utilisateurs, il s'arrête avec le message :

```text
La base contient déjà des données. Relancez avec --force pour tout effacer et remettre les données de démonstration.
```

Pour remplacer volontairement les données existantes, utilisez `--force`. Une copie de
sauvegarde datée est créée automatiquement dans `backend/sauvegardes/` avant le nettoyage :

```powershell
Set-Location "C:\Users\pc\Documents\mes projets\medislot\backend"
& ".venv\Scripts\python.exe" seed.py --force
```

Ne lancez jamais `seed.py`, ne supprimez pas `medislot.db` et ne videz pas une table sans
l'accord explicite de l'étudiante.

### 4. Démarrer l'API

```powershell
Set-Location "C:\Users\pc\Documents\mes projets\medislot\backend"
& ".venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

L'API et Swagger sont alors disponibles ici :

- API : <http://127.0.0.1:8000>
- Documentation Swagger : <http://127.0.0.1:8000/docs>

### 5. Installer et démarrer le front-end

Dans un second terminal PowerShell :

```powershell
Set-Location "C:\Users\pc\Documents\mes projets\medislot\frontend"
corepack pnpm install
corepack pnpm dev
```

L'interface est disponible ici :

<http://127.0.0.1:5173>

Le fichier [`frontend/.env`](./frontend/.env) doit contenir :

```env
VITE_API_URL=http://127.0.0.1:8000/api
```

### 6. Lancer les tests

```powershell
Set-Location "C:\Users\pc\Documents\mes projets\medislot\backend"
& ".venv\Scripts\python.exe" -m pytest -q
```

La suite comprend **39 tests**, y compris les tests dédiés aux quatre design patterns et à l'espace médecin.

## Comptes de démonstration

Le mot de passe est le même pour tous les comptes :

```text
Demo1234!
```

### Secrétaire

```text
Nadia Berrada
nadia.berrada@medislot.ma
```

### Médecins

```text
Dr. Amina Benali
amina.benali@medislot.ma

Dr. Youssef El Idrissi
youssef.elidrissi@medislot.ma

Dr. Salma Tazi
salma.tazi@medislot.ma
```

### Patients avec compte

```text
Karim Alaoui       karim.alaoui@medislot.ma
Sara Bennani       sara.bennani@medislot.ma
Omar Chraibi       omar.chraibi@medislot.ma
Leila Fassi        leila.fassi@medislot.ma
Mehdi Ouazzani     mehdi.ouazzani@medislot.ma
```

La secrétaire peut également enregistrer un patient sans compte depuis l'écran « Nouveau rendez-vous ».

## Fichiers ignorés par Git

Le fichier [`.gitignore`](./.gitignore) vérifié contient les exclusions suivantes :

- `.venv/`
- `.env`
- `*.db`
- `*.sqlite`
- `*.sqlite3`
- caches Python et pytest

`node_modules/` n'est pas encore présent dans le fichier `.gitignore` actuel. Il devra être ajouté avant de publier le dépôt sur GitHub afin d'éviter de versionner les dépendances front-end. Cette vérification est signalée ici sans modification de `.gitignore`, conformément au périmètre de cette étape.

## Perspectives

Les évolutions possibles, hors périmètre de la version actuelle, sont notamment :

- gestion du personnel et des rôles par un administrateur ;
- gestion de plusieurs cabinets ;
- notifications de rendez-vous ;
- amélioration des tableaux de bord et des statistiques ;
- migration vers PostgreSQL pour un déploiement de production ;
- ajout d'une journalisation et d'une supervision adaptées à la production ;
- amélioration de l'accessibilité et de la couverture des tests front-end.
