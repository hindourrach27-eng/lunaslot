# LunaSlot : partie SQL Oracle (Safae)

L'application Python fonctionne déjà avec Oracle 21c. Pour l'instant, les tables sont créées automatiquement par Python. Ton travail est de les remplacer par **tes propres scripts SQL**, puis d'ajouter les vues et le PL/SQL.

**Règle importante :** garde exactement les noms des tables, des colonnes, des séquences et de l'index. Python les utilise. Si un nom change, l'application ne marche plus.

## 0. À lire avant de commencer

### Ce que tu peux faire et ce que tu ne dois pas faire

| Tu peux | Tu ne dois pas |
|---|---|
| Créer des fichiers dans `oracle/` | Modifier `backend/` ou `frontend/` |
| Travailler dans `safae-sql` | Travailler dans `main` ou `hind-python` |
| Exécuter tes scripts sur **ton** Oracle | Changer les noms des tables ou des colonnes |
| Créer ton fichier `backend/.env` | Envoyer `.env` ou un mot de passe sur GitHub |
| Ouvrir une pull request vers `main` | **Fusionner (merge) dans `main`** : c'est Hind qui le fait |
| Demander de l'aide à une IA pour le SQL | La laisser modifier l'application ou faire des commits |

Une seule exception : `backend/.env`. Tu dois le créer sur ton PC, mais Git l'ignore.

**Tu ne peux pas abîmer le travail de Hind** si tu restes dans ta branche et si tu travailles sur ton propre PC.

### L'ordre du travail

1. Préparer ton PC (partie 1).
2. Écrire et tester `01`, `02`, `03` et `04`, **un fichier à la fois**.
3. Installer l'application et ajouter les données de démonstration (partie 9).
4. Écrire et tester `05` et `06`.
5. Envoyer ton travail et ouvrir une pull request, **sans la fusionner** (partie 10).

**Pour chaque fichier :**

1. Crée-le dans `oracle/` avec VS Code.
2. Écris le SQL et enregistre.
3. Copie-le dans SQL Developer, connexion `LUNASLOT`, puis appuie sur **F5**.
4. Lance la vérification indiquée.
5. Si c'est bon, fais un commit. Sinon, corrige avant de passer au suivant.

## 1. Préparer ton PC

### Le code

```powershell
git clone https://github.com/hindourrach27-eng/lunaslot.git
cd lunaslot
git switch --no-track -c safae-sql origin/hind-python
git branch
```

La branche `safae-sql` part de `hind-python`, qui contient déjà l'adaptation à Oracle. Ne pars pas de `main` : elle contient encore l'ancienne version SQLite. `git branch` doit afficher `* safae-sql`.

Tu travailles seulement dans la branche `safae-sql` et dans le dossier `oracle/`.

### L'utilisateur Oracle

Dans PowerShell :

```powershell
$env:ORACLE_SID = "XE"
sqlplus / as sysdba
```

Puis, avec un mot de passe fait seulement de lettres et de chiffres :

```sql
ALTER SESSION SET CONTAINER = XEPDB1;
CREATE USER lunaslot IDENTIFIED BY "TonMotDePasse" DEFAULT TABLESPACE users QUOTA UNLIMITED ON users;
GRANT CREATE SESSION, CREATE TABLE, CREATE SEQUENCE, CREATE TRIGGER, CREATE PROCEDURE, CREATE VIEW TO lunaslot;
EXIT
```

Dans SQL Developer, crée la connexion `LUNASLOT` : utilisateur `lunaslot`, hôte `localhost`, port `1521`, **nom de service** `XEPDB1`.

## 2. Les fichiers à créer

| Fichier | Contenu | Lien avec le cours |
|---|---|---|
| `01_tables.sql` | Tables, clés et contraintes | TP1 |
| `02_sequences.sql` | Séquences | TP2 |
| `03_index.sql` | Index unique pour RG2 | Hors TP |
| `04_vues.sql` | Trois vues | TP3 |
| `05_plsql.sql` | Trois blocs PL/SQL | TP4 |
| `06_transactions.sql` | `COMMIT` et `ROLLBACK` | TP2 |

Il n'y a **ni trigger, ni procédure stockée** à faire.

## 3. `01_tables.sql`

Crée les tables dans cet ordre, car chacune dépend des précédentes.

### `utilisateurs`

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | `NUMBER` | clé primaire |
| `nom` | `VARCHAR2(100 CHAR)` | `NOT NULL` |
| `prenom` | `VARCHAR2(100 CHAR)` | `NOT NULL` |
| `email` | `VARCHAR2(255 CHAR)` | `UNIQUE`, peut être vide |
| `mot_de_passe_hash` | `VARCHAR2(255 CHAR)` | peut être vide |
| `telephone` | `VARCHAR2(30 CHAR)` | `NOT NULL` |
| `role` | `VARCHAR2(10 CHAR)` | `NOT NULL`, `CHECK` : `PATIENT`, `SECRETAIRE` ou `MEDECIN` |

L'email et le mot de passe sont vides quand la secrétaire enregistre un patient sans compte.

### `patients`

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | `NUMBER` | clé primaire **et** clé étrangère vers `utilisateurs(id)` |
| `date_naissance` | `DATE` | `NOT NULL` |
| `adresse` | `VARCHAR2(255 CHAR)` | peut être vide |

### `medecins`

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | `NUMBER` | clé primaire **et** clé étrangère vers `utilisateurs(id)` |
| `specialite` | `VARCHAR2(150 CHAR)` | `NOT NULL` |

La secrétaire n'a pas de table : la colonne `role` suffit.

### `creneaux`

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | `NUMBER` | clé primaire |
| `medecin_id` | `NUMBER` | `NOT NULL`, clé étrangère vers `medecins(id)` |
| `date_creneau` | `DATE` | `NOT NULL` |
| `heure_debut` | `VARCHAR2(5 CHAR)` | `NOT NULL`, format `'09:00'` |
| `heure_fin` | `VARCHAR2(5 CHAR)` | `NOT NULL`, `CHECK (heure_fin > heure_debut)` |
| `est_reserve` | `NUMBER(1)` | `DEFAULT 0 NOT NULL`, `CHECK` : 0 ou 1 |
| `est_bloque` | `NUMBER(1)` | `DEFAULT 0 NOT NULL`, `CHECK` : 0 ou 1 |
| `raison_blocage` | `VARCHAR2(255 CHAR)` | peut être vide |

Ajoute aussi `UNIQUE (medecin_id, date_creneau, heure_debut)`.

Les heures sont en texte, car Oracle n'a pas de type « heure seule ».

### `rendez_vous`

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | `NUMBER` | clé primaire |
| `patient_id` | `NUMBER` | `NOT NULL`, clé étrangère vers `patients(id)` |
| `creneau_id` | `NUMBER` | `NOT NULL`, clé étrangère vers `creneaux(id)` |
| `motif` | `VARCHAR2(500 CHAR)` | `NOT NULL` |
| `date_creation` | `TIMESTAMP` | `DEFAULT SYSTIMESTAMP NOT NULL` |
| `statut` | `VARCHAR2(8 CHAR)` | `DEFAULT 'CONFIRME' NOT NULL`, `CHECK` : `CONFIRME`, `TERMINE`, `ANNULE` ou `ABSENT` |

### `consultations`

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | `NUMBER` | clé primaire |
| `rendez_vous_id` | `NUMBER` | `NOT NULL`, `UNIQUE`, clé étrangère vers `rendez_vous(id)` |
| `date_consultation` | `TIMESTAMP` | `DEFAULT SYSTIMESTAMP NOT NULL` |
| `diagnostic` | `CLOB` | `NOT NULL` |
| `prescription` | `CLOB` | peut être vide |
| `observations` | `CLOB` | peut être vide |

Le `UNIQUE` garantit une seule consultation par rendez-vous (RG7).

### Exemple à suivre

Voici les deux premières tables. Fais les quatre autres de la même façon.

```sql
CREATE TABLE utilisateurs (
    id                NUMBER CONSTRAINT pk_utilisateurs PRIMARY KEY,
    nom               VARCHAR2(100 CHAR) NOT NULL,
    prenom            VARCHAR2(100 CHAR) NOT NULL,
    email             VARCHAR2(255 CHAR) CONSTRAINT uq_utilisateurs_email UNIQUE,
    mot_de_passe_hash VARCHAR2(255 CHAR),
    telephone         VARCHAR2(30 CHAR) NOT NULL,
    role              VARCHAR2(10 CHAR) NOT NULL,
    CONSTRAINT ck_utilisateurs_role
        CHECK (role IN ('PATIENT', 'SECRETAIRE', 'MEDECIN'))
);

CREATE TABLE patients (
    id             NUMBER CONSTRAINT pk_patients PRIMARY KEY,
    date_naissance DATE NOT NULL,
    adresse        VARCHAR2(255 CHAR),
    CONSTRAINT fk_patients_utilisateurs
        FOREIGN KEY (id) REFERENCES utilisateurs (id)
);
```

### Vérification

```sql
SELECT table_name FROM user_tables;
DESC creneaux
```

Tu dois voir **6 tables**, puis les 8 colonnes de `creneaux`.

## 4. `02_sequences.sql`

Crée quatre séquences qui commencent à 1 :

- `seq_utilisateurs`
- `seq_creneaux`
- `seq_rendez_vous`
- `seq_consultations`

Exemple : `CREATE SEQUENCE seq_utilisateurs START WITH 1 INCREMENT BY 1;`

**Vérification :** `SELECT sequence_name FROM user_sequences;` doit afficher **4 séquences**.

Il n'y a pas de séquence pour `patients` et `medecins`, car ils reprennent l'identifiant de `utilisateurs`.

## 5. `03_index.sql`

Règle RG2 : un créneau ne peut avoir qu'un seul rendez-vous **confirmé**.

```sql
CREATE UNIQUE INDEX uq_rdv_creneau_confirme
ON rendez_vous (CASE WHEN statut = 'CONFIRME' THEN creneau_id END);
```

**Vérification :** la requête suivante doit afficher `UNIQUE`.

```sql
SELECT uniqueness FROM user_indexes WHERE index_name = 'UQ_RDV_CRENEAU_CONFIRME';
```

**Pour l'expliquer au prof :** si le rendez-vous est confirmé, l'index contient le numéro du créneau, donc deux rendez-vous confirmés sont refusés. Sinon, l'expression vaut `NULL`, et Oracle n'enregistre pas ces lignes dans l'index. Un créneau annulé peut donc être repris.

## 6. `04_vues.sql`

1. **`VUE_PLANNING`** : date, heure, médecin, patient, motif et statut de chaque rendez-vous.
2. **`VUE_RDV_AUJOURDHUI`** : les rendez-vous du jour. Utilise `TRUNC(date_creneau) = TRUNC(SYSDATE)`.
3. **`VUE_CRENEAUX_LIBRES`** : les créneaux ni réservés ni bloqués, avec `WITH CHECK OPTION`.

La première vue lit deux fois `utilisateurs` : une fois pour le médecin, une fois pour le patient.

```sql
CREATE OR REPLACE VIEW vue_planning AS
SELECT r.id AS rdv_id, c.date_creneau, c.heure_debut,
       um.nom AS medecin_nom, up.nom AS patient_nom, up.prenom AS patient_prenom,
       r.motif, r.statut
FROM rendez_vous r
JOIN creneaux c      ON c.id  = r.creneau_id
JOIN utilisateurs um ON um.id = c.medecin_id
JOIN utilisateurs up ON up.id = r.patient_id;
```

Pour les deux autres :

- `VUE_RDV_AUJOURDHUI` peut lire `vue_planning` et ajouter la condition sur la date ;
- `VUE_CRENEAUX_LIBRES` lit seulement `creneaux`, avec `est_reserve = 0 AND est_bloque = 0`. Mets ces deux colonnes dans le `SELECT`.

**Vérification :** `SELECT view_name FROM user_views;` doit afficher **3 vues**. Elles sont vides pour l'instant, c'est normal.

Plus tard, quand tu auras des données, teste le `CHECK OPTION` : essaie de bloquer un créneau à travers `VUE_CRENEAUX_LIBRES`. Oracle doit refuser avec `ORA-01402`, car la ligne sortirait de la vue.

```sql
UPDATE vue_creneaux_libres SET est_bloque = 1 WHERE ROWNUM = 1;
```

Pour chaque vue, note en commentaire si elle est modifiable et pourquoi, comme dans le TP3.

## 7. `05_plsql.sql`

Fais d'abord la partie 9, pour avoir des données. Commence le fichier par `SET SERVEROUTPUT ON`.

1. **Curseur** : pour un médecin donné, afficher la date, l'heure, le patient et le statut de ses rendez-vous.
2. **Pourcentages** : afficher le pourcentage de rendez-vous par statut, comme l'exercice 6 du TP4. Prévois le cas où il n'y a aucun rendez-vous, pour éviter une division par zéro.
3. **Exceptions** : chercher un patient par son nom avec `SELECT ... INTO`, et traiter `NO_DATA_FOUND` et `TOO_MANY_ROWS`.

Exemple pour le premier bloc :

```sql
DECLARE
    v_medecin_id NUMBER := 2;  -- choisir un id de la table medecins
    CURSOR c_rdv IS
        SELECT c.date_creneau, c.heure_debut, u.nom, r.statut
        FROM rendez_vous r
        JOIN creneaux c     ON c.id = r.creneau_id
        JOIN utilisateurs u ON u.id = r.patient_id
        WHERE c.medecin_id = v_medecin_id
        ORDER BY c.date_creneau, c.heure_debut;
BEGIN
    FOR ligne IN c_rdv LOOP
        DBMS_OUTPUT.PUT_LINE(TO_CHAR(ligne.date_creneau, 'DD-MM-YYYY') || ' '
            || ligne.heure_debut || ' ' || ligne.nom || ' ' || ligne.statut);
    END LOOP;
END;
/
```

Pour les deux autres :

- **Pourcentages :** compte d'abord tous les rendez-vous avec `SELECT COUNT(*) INTO v_total`. Si `v_total = 0`, affiche un message. Sinon, parcours un curseur avec `GROUP BY statut` et affiche `ROUND(nombre * 100 / v_total, 1)`.
- **Exceptions :** teste trois noms. Un nom présent une fois affiche le patient, un nom inconnu déclenche `NO_DATA_FOUND`, et un nom porté par deux patients déclenche `TOO_MANY_ROWS`. Les données de démonstration n'ont pas de nom en double : dans l'application, crée d'abord un compte patient avec le nom `Alaoui`.

Termine chaque bloc par une ligne contenant seulement `/`.

**Vérification :** les résultats s'affichent dans le panneau de sortie de SQL Developer, sans erreur `ORA-`.

## 8. `06_transactions.sql`

Montre une réservation, qui demande **deux opérations ensemble** : ajouter le rendez-vous avec `seq_rendez_vous.NEXTVAL`, puis mettre `est_reserve = 1` sur le créneau.

Trouve d'abord un patient et un créneau libre :

```sql
SELECT id FROM patients;
SELECT id FROM vue_creneaux_libres WHERE date_creneau > SYSDATE AND ROWNUM <= 5;
```

Les deux opérations, en remplaçant `5` par l'id du patient et `100` par l'id du créneau :

```sql
INSERT INTO rendez_vous (id, patient_id, creneau_id, motif, statut)
VALUES (seq_rendez_vous.NEXTVAL, 5, 100, 'Test transaction', 'CONFIRME');

UPDATE creneaux SET est_reserve = 1 WHERE id = 100;
```

1. Fais les deux opérations, puis `ROLLBACK`, et vérifie que rien n'a changé.
2. Refais-les, puis `COMMIT`.
3. Essaie un deuxième rendez-vous confirmé sur le même créneau. Oracle doit refuser avec `ORA-00001`, grâce à l'index.

## 9. Tester avec l'application

Il te faut **Python 3.11** et **Node.js**. Lance les commandes depuis le dossier `lunaslot`.

1. Installe le back-end :

```powershell
Set-Location backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

   Ouvre `backend/.env` et mets ces deux lignes. Laisse les autres comme elles sont :

```text
DATABASE_URL=oracle+oracledb://lunaslot:TonMotDePasse@localhost:1521/?service_name=XEPDB1
CREER_TABLES=false
```

   `CREER_TABLES=false` empêche Python de créer les tables à ta place.

2. Vérifie que `01`, `02`, `03` et `04` sont déjà exécutés sur ton Oracle.
3. Mets les données de démonstration, **seulement sur ta base vide**, depuis `backend` :

```powershell
.\.venv\Scripts\python.exe seed.py
```

   Tu dois voir `Données de démonstration créées.` Si tu as une erreur `KeyError` un **vendredi**, c'est un défaut connu du script : rien n'est enregistré, relance-le un autre jour.

   N'ajoute jamais `--force` : cette option efface toutes les données.

4. Démarre le back-end, toujours depuis `backend` :

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

5. Dans un **deuxième terminal**, depuis `lunaslot`, démarre le front-end :

```powershell
Set-Location frontend
npm install
npm run dev
```

6. Ouvre http://127.0.0.1:5173 et utilise les liens « Accès démo ». En patient, prends un rendez-vous dans plus de 2 jours, annule-le, puis reprends le même créneau.
7. Passe ensuite à `05` et `06`.

### Si quelque chose ne marche pas

| Message | Cause probable | Que faire |
|---|---|---|
| `ORA-00942` | Une table manque | Exécuter `01_tables.sql` |
| `ORA-00955` | L'objet existe déjà | Voir « Recommencer à zéro » |
| `ORA-02289` | Une séquence manque | Exécuter `02_sequences.sql` |
| `ORA-00904` | Un nom de colonne est différent | Comparer avec la partie 3 |
| `ORA-01017` | Mauvais mot de passe | Vérifier `.env` |
| `No module named 'app'` | Mauvais dossier | Aller dans `backend` |

**Recommencer à zéro**, seulement sur **ton** PC. Cela efface toutes les données de ta base LunaSlot, jamais celles de Hind :

```sql
DROP TABLE consultations;
DROP TABLE rendez_vous;
DROP TABLE creneaux;
DROP TABLE medecins;
DROP TABLE patients;
DROP TABLE utilisateurs;
DROP SEQUENCE seq_utilisateurs;
DROP SEQUENCE seq_creneaux;
DROP SEQUENCE seq_rendez_vous;
DROP SEQUENCE seq_consultations;
```

Exécute ensuite `01`, `02`, `03` et `04`, puis relance `seed.py`.

**Si tu as modifié l'application par erreur**, ne fais pas de commit. Lance `git status` et envoie le résultat à Hind.

## 10. Avant de rendre la main à Hind

- [ ] Les six fichiers sont dans `oracle/`.
- [ ] `01` à `04` s'exécutent sans erreur sur une base vide.
- [ ] L'application marche avec `CREER_TABLES=false`.
- [ ] Un créneau annulé peut être repris.
- [ ] Aucun mot de passe et aucun fichier `.env` dans Git.

Depuis le dossier `lunaslot` :

```powershell
git branch --show-current
git add oracle
git status --short
```

Tu dois voir `safae-sql`, et devant les fichiers ajoutés seulement des chemins qui commencent par `oracle/`. Ensuite :

```powershell
git commit -m "Scripts SQL Oracle"
git push -u origin safae-sql
```

### Ouvrir la pull request

Fais-le seulement quand **toutes les cases sont cochées**.

1. Ouvre https://github.com/hindourrach27-eng/lunaslot, puis **Pull requests → New pull request**.
2. Choisis **base : `main`** et **compare : `safae-sql`**.
3. Titre : `Partie SQL Oracle`.
4. Dans la description, écris ce que tu as testé et ce qui ne marche pas encore, s'il y a un problème.
5. Clique sur **Create pull request**, puis préviens Hind.

La pull request montre aussi les fichiers Python de Hind : c'est normal, car ta branche contient son travail.

### Ensuite, tu t'arrêtes là

**Ne clique jamais sur « Merge pull request »**, même si GitHub affiche un bouton vert. Ce bouton veut seulement dire qu'il n'y a pas de conflit, pas que l'application marche.

C'est **Hind** qui vérifie les tests, les scripts et l'application, puis qui fusionne dans `main`.

Si elle demande une correction, modifie le fichier dans `safae-sql`, puis refais `git add oracle`, `git commit` et `git push`. La pull request se met à jour toute seule : n'en ouvre pas une deuxième.
