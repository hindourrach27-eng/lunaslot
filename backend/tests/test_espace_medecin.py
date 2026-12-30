from datetime import date, time, timedelta

import pytest
from sqlalchemy.orm import Session

from app.models.enums import RoleUtilisateur, StatutRDV
from app.models.medecin import Medecin
from app.models.rendez_vous import RendezVous
from app.services.exceptions import ErreurMetier
from app.services.service_consultation import (
    patients_medecin,
    planning_medecin,
    prochains_rendez_vous,
)
from app.services.service_rendez_vous import prendre_rendez_vous
from tests.conftest import creer_creneau


def test_planning_semaine_ne_retient_que_les_rendez_vous_du_medecin(
    db: Session, utilisateurs, date_future: date
) -> None:
    autre_medecin = Medecin(
        nom="Idrissi",
        prenom="Youssef",
        telephone="0644444444",
        role=RoleUtilisateur.MEDECIN,
        specialite="Pédiatrie",
    )
    db.add(autre_medecin)
    db.commit()

    prendre_rendez_vous(
        db,
        utilisateurs["patient"].id,
        creer_creneau(db, utilisateurs["medecin"].id, date_future).id,
        "Suivi",
    )
    prendre_rendez_vous(
        db,
        utilisateurs["patient"].id,
        creer_creneau(db, autre_medecin.id, date_future, time(10)).id,
        "Autre médecin",
    )

    resultat = planning_medecin(
        db,
        utilisateurs["medecin"].id,
        date_future,
        vue="semaine",
    )

    assert len(resultat["rendez_vous"]) == 1
    assert resultat["rendez_vous"][0].creneau.medecin_id == utilisateurs["medecin"].id


def test_prochains_rendez_vous_sont_futurs_confirmes_et_limites(
    db: Session, utilisateurs, date_future: date
) -> None:
    for index in range(6):
        prendre_rendez_vous(
            db,
            utilisateurs["patient"].id,
            creer_creneau(
                db,
                utilisateurs["medecin"].id,
                date_future + timedelta(days=index),
                time(9),
            ).id,
            f"Motif {index}",
        )

    resultat = prochains_rendez_vous(
        db,
        utilisateurs["medecin"].id,
        limite=5,
        apres=date_future,
    )

    assert len(resultat) == 5
    assert [rdv.motif for rdv in resultat] == [f"Motif {index}" for index in range(1, 6)]


def test_patients_medecin_et_historique_respectent_rg9(
    db: Session, utilisateurs, date_future: date
) -> None:
    autre_medecin = Medecin(
        nom="Idrissi",
        prenom="Youssef",
        telephone="0644444444",
        role=RoleUtilisateur.MEDECIN,
        specialite="Pédiatrie",
    )
    db.add(autre_medecin)
    db.commit()
    patient_du_premier = utilisateurs["patient"]

    prendre_rendez_vous(
        db,
        patient_du_premier.id,
        creer_creneau(db, utilisateurs["medecin"].id, date_future).id,
        "Suivi",
    )
    patient_autre = type(patient_du_premier)(
        nom="Bennani",
        prenom="Sara",
        telephone="0633333333",
        date_naissance=date(1992, 2, 2),
        role=RoleUtilisateur.PATIENT,
    )
    db.add(patient_autre)
    db.commit()
    prendre_rendez_vous(
        db,
        patient_autre.id,
        creer_creneau(db, autre_medecin.id, date_future, time(10)).id,
        "Autre suivi",
    )

    patients = patients_medecin(db, utilisateurs["medecin"].id)
    assert [patient["id"] for patient in patients] == [patient_du_premier.id]

    from app.services.service_patients import historique_patient

    with pytest.raises(ErreurMetier) as erreur:
        historique_patient(db, utilisateurs["medecin"], patient_autre.id)
    assert erreur.value.code_http == 403


def test_historique_medecin_contient_tous_les_rendez_vous_et_respecte_rg9(
    db: Session, utilisateurs, date_future: date
) -> None:
    premier = creer_creneau(db, utilisateurs["medecin"].id, date_future, time(9))
    second = creer_creneau(db, utilisateurs["medecin"].id, date_future + timedelta(days=1), time(10))
    autre = creer_creneau(db, utilisateurs["medecin"].id, date_future + timedelta(days=2), time(11))
    premier.est_reserve = True
    second.est_reserve = True
    autre.est_reserve = True
    rendez_vous = [
        RendezVous(
            patient_id=utilisateurs["patient"].id,
            creneau_id=premier.id,
            motif="Terminé",
            statut=StatutRDV.TERMINE,
        ),
        RendezVous(
            patient_id=utilisateurs["patient"].id,
            creneau_id=second.id,
            motif="À venir",
            statut=StatutRDV.CONFIRME,
        ),
        RendezVous(
            patient_id=utilisateurs["patient"].id,
            creneau_id=autre.id,
            motif="Absent",
            statut=StatutRDV.ABSENT,
        ),
    ]
    db.add_all(rendez_vous)
    db.commit()

    from app.services.service_consultation import rendez_vous_patient_medecin

    resultat = rendez_vous_patient_medecin(
        db,
        utilisateurs["medecin"].id,
        utilisateurs["patient"].id,
    )

    assert [rdv.motif for rdv in resultat] == ["Absent", "À venir", "Terminé"]
    assert [rdv.statut for rdv in resultat] == [
        StatutRDV.ABSENT,
        StatutRDV.CONFIRME,
        StatutRDV.TERMINE,
    ]
