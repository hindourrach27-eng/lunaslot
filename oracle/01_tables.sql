-- LunaSlot : creation des tables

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

CREATE TABLE medecins (
    id         NUMBER CONSTRAINT pk_medecins PRIMARY KEY,
    specialite VARCHAR2(150 CHAR) NOT NULL,
    CONSTRAINT fk_medecins_utilisateurs
        FOREIGN KEY (id) REFERENCES utilisateurs (id)
);

CREATE TABLE creneaux (
    id             NUMBER CONSTRAINT pk_creneaux PRIMARY KEY,
    medecin_id     NUMBER NOT NULL,
    date_creneau   DATE NOT NULL,
    heure_debut    VARCHAR2(5 CHAR) NOT NULL,
    heure_fin      VARCHAR2(5 CHAR) NOT NULL,
    est_reserve    NUMBER(1) DEFAULT 0 NOT NULL,
    est_bloque     NUMBER(1) DEFAULT 0 NOT NULL,
    raison_blocage VARCHAR2(255 CHAR),
    CONSTRAINT fk_creneaux_medecins
        FOREIGN KEY (medecin_id) REFERENCES medecins (id),
    CONSTRAINT ck_creneaux_heures CHECK (heure_fin > heure_debut),
    CONSTRAINT ck_creneaux_reserve CHECK (est_reserve IN (0, 1)),
    CONSTRAINT ck_creneaux_bloque CHECK (est_bloque IN (0, 1)),
    CONSTRAINT uq_creneaux_medecin UNIQUE (medecin_id, date_creneau, heure_debut)
);

CREATE TABLE rendez_vous (
    id            NUMBER CONSTRAINT pk_rendez_vous PRIMARY KEY,
    patient_id    NUMBER NOT NULL,
    creneau_id    NUMBER NOT NULL,
    motif         VARCHAR2(500 CHAR) NOT NULL,
    date_creation TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
    statut        VARCHAR2(8 CHAR) DEFAULT 'CONFIRME' NOT NULL,
    CONSTRAINT fk_rdv_patients
        FOREIGN KEY (patient_id) REFERENCES patients (id),
    CONSTRAINT fk_rdv_creneaux
        FOREIGN KEY (creneau_id) REFERENCES creneaux (id),
    CONSTRAINT ck_rdv_statut
        CHECK (statut IN ('CONFIRME', 'TERMINE', 'ANNULE', 'ABSENT'))
);

CREATE TABLE consultations (
    id                NUMBER CONSTRAINT pk_consultations PRIMARY KEY,
    rendez_vous_id    NUMBER NOT NULL,
    date_consultation TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
    diagnostic        CLOB NOT NULL,
    prescription      CLOB,
    observations      CLOB,
    CONSTRAINT uq_consultations_rdv UNIQUE (rendez_vous_id),
    CONSTRAINT fk_consultations_rdv
        FOREIGN KEY (rendez_vous_id) REFERENCES rendez_vous (id)
);