from datetime import date, datetime, time, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.creneau import Creneau
from app.models.enums import RoleUtilisateur
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.secretaire import Secretaire
from app.securite import hacher_mot_de_passe


@pytest.fixture
def client_api() -> TestClient:
    moteur = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(moteur)
    session_factory = sessionmaker(bind=moteur, autoflush=False)
    session = session_factory()
    mot_de_passe_hash = hacher_mot_de_passe("Demo1234!")
    patient = Patient(
        nom="Alaoui",
        prenom="Karim",
        email="karim.api@example.com",
        mot_de_passe_hash=mot_de_passe_hash,
        telephone="0600000001",
        role=RoleUtilisateur.PATIENT,
        date_naissance=date(1990, 1, 1),
    )
    deuxieme_patient = Patient(
        nom="Bennani",
        prenom="Sara",
        email="sara.api@example.com",
        mot_de_passe_hash=mot_de_passe_hash,
        telephone="0600000002",
        role=RoleUtilisateur.PATIENT,
        date_naissance=date(1992, 2, 2),
    )
    medecin = Medecin(
        nom="Benali",
        prenom="Amina",
        email="amina.api@example.com",
        mot_de_passe_hash=mot_de_passe_hash,
        telephone="0600000003",
        role=RoleUtilisateur.MEDECIN,
        specialite="Cardiologie",
    )
    secretaire = Secretaire(
        nom="Berrada",
        prenom="Nadia",
        email="nadia.api@example.com",
        mot_de_passe_hash=mot_de_passe_hash,
        telephone="0600000004",
        role=RoleUtilisateur.SECRETAIRE,
    )
    session.add_all([patient, deuxieme_patient, medecin, secretaire])
    session.commit()
    session.refresh(medecin)
    maintenant = datetime.now()
    heure_debut = (maintenant + timedelta(hours=1)).time().replace(second=0, microsecond=0)
    creneau = Creneau(
        medecin_id=medecin.id,
        date=date.today(),
        heure_debut=heure_debut,
        heure_fin=(datetime.combine(date.today(), heure_debut) + timedelta(minutes=30)).time(),
    )
    session.add(creneau)
    session.commit()
    session.close()

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    moteur.dispose()


def connecter(client: TestClient, email: str) -> str:
    response = client.post(
        "/api/auth/connexion",
        json={"email": email, "mot_de_passe": "Demo1234!"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def test_scenario_api_complet(client_api: TestClient) -> None:
    token_patient = connecter(client_api, "karim.api@example.com")
    headers_patient = {"Authorization": f"Bearer {token_patient}"}
    medecins = client_api.get("/api/medecins", headers=headers_patient)
    assert medecins.status_code == 200
    medecin_id = medecins.json()[0]["id"]

    libres = client_api.get(
        f"/api/medecins/{medecin_id}/creneaux-libres",
        params={"debut": str(date.today()), "fin": str(date.today())},
        headers=headers_patient,
    )
    assert libres.status_code == 200
    creneau_id = libres.json()[0]["id"]

    reservation = client_api.post(
        "/api/rendez-vous",
        json={"creneau_id": creneau_id, "motif": "Contrôle"},
        headers=headers_patient,
    )
    assert reservation.status_code == 201
    rdv_id = reservation.json()["id"]

    token_deuxieme_patient = connecter(client_api, "sara.api@example.com")
    conflit = client_api.post(
        "/api/rendez-vous",
        json={"creneau_id": creneau_id, "motif": "Conflit"},
        headers={"Authorization": f"Bearer {token_deuxieme_patient}"},
    )
    assert conflit.status_code == 409

    mes_rdv = client_api.get("/api/rendez-vous/mes-rendez-vous", headers=headers_patient)
    assert mes_rdv.status_code == 200
    assert mes_rdv.json()[0]["statut"] == "CONFIRME"

    token_secretaire = connecter(client_api, "nadia.api@example.com")
    planning = client_api.get(
        "/api/planning",
        params={"date": str(date.today()), "vue": "jour"},
        headers={"Authorization": f"Bearer {token_secretaire}"},
    )
    assert planning.status_code == 200
    assert any(element["rendez_vous_id"] == rdv_id for element in planning.json())

    token_medecin = connecter(client_api, "amina.api@example.com")
    consultation = client_api.post(
        "/api/consultations",
        json={"rendez_vous_id": rdv_id, "diagnostic": "État stable"},
        headers={"Authorization": f"Bearer {token_medecin}"},
    )
    assert consultation.status_code == 201

    planning_medecin = client_api.get(
        "/api/medecin/planning",
        params={"date": str(date.today())},
        headers={"Authorization": f"Bearer {token_medecin}"},
    )
    assert planning_medecin.status_code == 200
    assert planning_medecin.json()["termines"] == 1
    assert planning_medecin.json()["creneaux_ouverts"] == 1
    assert planning_medecin.json()["creneaux_libres"] == 0


def test_patient_recoit_403_sur_route_secretaire(client_api: TestClient) -> None:
    token_patient = connecter(client_api, "karim.api@example.com")
    response = client_api.get(
        "/api/patients",
        headers={"Authorization": f"Bearer {token_patient}"},
    )
    assert response.status_code == 403
