import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["CREER_TABLES"] = "true"

from collections.abc import Generator
from datetime import date, timedelta, time

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models.enums import RoleUtilisateur
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.secretaire import Secretaire


@pytest.fixture
def db() -> Generator[Session, None, None]:
    moteur = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(moteur)
    session_factory = sessionmaker(bind=moteur, autoflush=False)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
        moteur.dispose()


@pytest.fixture
def utilisateurs(db: Session) -> dict[str, object]:
    patient = Patient(
        nom="Alaoui",
        prenom="Karim",
        email="karim@example.com",
        mot_de_passe_hash="hash",
        telephone="0600000000",
        role=RoleUtilisateur.PATIENT,
        date_naissance=date(1990, 1, 1),
        adresse="Rabat",
    )
    medecin = Medecin(
        nom="Benali",
        prenom="Amina",
        email="amina@example.com",
        mot_de_passe_hash="hash",
        telephone="0611111111",
        role=RoleUtilisateur.MEDECIN,
        specialite="Cardiologie",
    )
    secretaire = Secretaire(
        nom="Berrada",
        prenom="Nadia",
        email="nadia@example.com",
        mot_de_passe_hash="hash",
        telephone="0622222222",
        role=RoleUtilisateur.SECRETAIRE,
    )
    db.add_all([patient, medecin, secretaire])
    db.commit()
    db.refresh(patient)
    db.refresh(medecin)
    db.refresh(secretaire)
    return {"patient": patient, "medecin": medecin, "secretaire": secretaire}


@pytest.fixture
def date_future() -> date:
    return date.today() + timedelta(days=7)


def creer_creneau(db: Session, medecin_id: int, date_creneau: date, debut: time = time(9)) -> object:
    from app.models.creneau import Creneau

    creneau = Creneau(
        medecin_id=medecin_id,
        date=date_creneau,
        heure_debut=debut,
        heure_fin=(datetime_combine(date_creneau, debut, 30)),
    )
    db.add(creneau)
    db.commit()
    db.refresh(creneau)
    return creneau


def datetime_combine(date_creneau: date, debut: time, minutes: int) -> time:
    from datetime import datetime, timedelta

    return (datetime.combine(date_creneau, debut) + timedelta(minutes=minutes)).time()
