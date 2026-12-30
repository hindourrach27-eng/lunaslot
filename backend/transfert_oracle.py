"""Copie les données de medislot.db (SQLite) vers Oracle.

medislot.db est ouvert en lecture seule : il n'est jamais modifié.
Le script s'arrête si Oracle contient déjà des utilisateurs.
"""

import sqlite3
from datetime import date, datetime, time
from pathlib import Path

from sqlalchemy import func, select, text

from app import models  # noqa: F401  (déclare les tables)
from app.database import Base, engine

SOURCE = Path(__file__).with_name("medislot.db")
# Ordre important : une table vient après celles dont elle dépend.
TABLES = ["utilisateurs", "patients", "medecins", "creneaux", "rendez_vous", "consultations"]
SEQUENCES = ["utilisateurs", "creneaux", "rendez_vous", "consultations"]
ANCIENS_NOMS = {
    "creneaux": {"date": "date_creneau"},
    "consultations": {"date": "date_consultation"},
}
CONVERSIONS = {
    "date_naissance": date.fromisoformat,
    "date_creneau": date.fromisoformat,
    "heure_debut": time.fromisoformat,
    "heure_fin": time.fromisoformat,
    "date_creation": datetime.fromisoformat,
    "date_consultation": datetime.fromisoformat,
    "est_reserve": bool,
    "est_bloque": bool,
}


def lire_table(source: sqlite3.Connection, nom: str) -> list[dict]:
    lignes = []
    for ligne in source.execute(f"SELECT * FROM {nom} ORDER BY id"):
        valeurs = {}
        for ancien_nom in ligne.keys():
            colonne = ANCIENS_NOMS.get(nom, {}).get(ancien_nom, ancien_nom)
            valeur = ligne[ancien_nom]
            if valeur is not None and colonne in CONVERSIONS:
                valeur = CONVERSIONS[colonne](valeur)
            valeurs[colonne] = valeur
        lignes.append(valeurs)
    return lignes


def transferer() -> None:
    if engine.dialect.name != "oracle":
        raise SystemExit("Arrêt : DATABASE_URL ne pointe pas vers Oracle.")
    if not SOURCE.exists():
        raise SystemExit(f"Arrêt : {SOURCE} est introuvable.")

    source = sqlite3.connect(f"{SOURCE.as_uri()}?mode=ro", uri=True)
    source.row_factory = sqlite3.Row
    donnees = {nom: lire_table(source, nom) for nom in TABLES}
    source.close()

    tables = Base.metadata.tables
    # Tout est copié dans une seule transaction : en cas d'erreur, rien n'est gardé.
    with engine.begin() as connexion:
        if connexion.scalar(select(func.count()).select_from(tables["utilisateurs"])):
            raise SystemExit("Arrêt : Oracle contient déjà des utilisateurs. Rien n'a été copié.")
        for nom in TABLES:
            if donnees[nom]:
                connexion.execute(tables[nom].insert(), donnees[nom])
            nombre = connexion.scalar(select(func.count()).select_from(tables[nom]))
            if nombre != len(donnees[nom]):
                raise RuntimeError(f"{nom} : {nombre} lignes au lieu de {len(donnees[nom])}.")
            print(f"{nom:<15} {nombre} lignes copiées")

    # Les séquences doivent repartir après le plus grand identifiant copié.
    with engine.begin() as connexion:
        for nom in SEQUENCES:
            suivant = max((ligne["id"] for ligne in donnees[nom]), default=0) + 1
            connexion.execute(text(f"ALTER SEQUENCE seq_{nom} RESTART START WITH {suivant}"))
            print(f"seq_{nom:<15} repart à {suivant}")
    print("Transfert terminé.")


if __name__ == "__main__":
    transferer()
