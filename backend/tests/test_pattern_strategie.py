from datetime import datetime, timedelta
from types import SimpleNamespace

from app.models.enums import StatutRDV
from app.patterns.strategie_annulation import AnnulationPatient, AnnulationSecretaire


def creer_rdv(maintenant: datetime, heures_avant: int) -> SimpleNamespace:
    debut = maintenant + timedelta(hours=heures_avant)
    return SimpleNamespace(
        statut=StatutRDV.CONFIRME,
        creneau=SimpleNamespace(date=debut.date(), heure_debut=debut.time()),
    )


def test_annulation_patient_plus_de_24_heures() -> None:
    maintenant = datetime(2026, 10, 23, 18, 0)
    assert AnnulationPatient().peut_annuler(creer_rdv(maintenant, 25), maintenant)


def test_annulation_patient_moins_de_24_heures() -> None:
    maintenant = datetime(2026, 10, 23, 18, 0)
    assert not AnnulationPatient().peut_annuler(creer_rdv(maintenant, 23), maintenant)


def test_annulation_secretaire_plus_de_24_heures() -> None:
    maintenant = datetime(2026, 10, 23, 18, 0)
    assert AnnulationSecretaire().peut_annuler(creer_rdv(maintenant, 25), maintenant)


def test_annulation_secretaire_moins_de_24_heures() -> None:
    maintenant = datetime(2026, 10, 23, 18, 0)
    assert AnnulationSecretaire().peut_annuler(creer_rdv(maintenant, 23), maintenant)
