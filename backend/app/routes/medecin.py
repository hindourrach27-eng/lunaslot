from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.schemas.patient import PatientMedecinResume
from app.securite import exiger_roles
from app.services.service_consultation import (
    patients_medecin,
    planning_medecin,
    prochains_rendez_vous,
)

router = APIRouter(prefix="/api/medecin", tags=["Médecin"])


def calculer_age(date_naissance: date, aujourd_hui: date) -> int:
    return aujourd_hui.year - date_naissance.year - (
        (aujourd_hui.month, aujourd_hui.day)
        < (date_naissance.month, date_naissance.day)
    )


@router.get("/planning")
def mon_planning(
    date_reference: date = Query(alias="date"),
    vue: str = Query(default="jour", pattern="^(jour|semaine)$"),
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.MEDECIN)),
):
    resultat = planning_medecin(db, utilisateur.id, date_reference, vue)
    return {
        "rendez_vous": [
            {
                "id": rdv.id,
                **({"date": rdv.creneau.date} if vue == "semaine" else {}),
                "heure": rdv.creneau.heure_debut,
                "patient_id": rdv.patient_id,
                "patient_nom": rdv.patient.nom,
                "patient_prenom": rdv.patient.prenom,
                "patient_age": calculer_age(rdv.patient.date_naissance, date_reference),
                "patient_telephone": rdv.patient.telephone,
                "motif": rdv.motif,
                "statut": rdv.statut,
            }
            for rdv in resultat["rendez_vous"]
        ],
        "creneaux_ouverts": resultat["creneaux_ouverts"],
        "creneaux_libres": resultat["creneaux_libres"],
        "a_venir": resultat["a_venir"],
        "termines": resultat["termines"],
        "absents": resultat["absents"],
    }


@router.get("/prochains-rendez-vous")
def mes_prochains_rendez_vous(
    limite: int = Query(default=5, ge=1, le=20),
    apres: date | None = Query(default=None),
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.MEDECIN)),
):
    return [
        {
            "id": rdv.id,
            "date": rdv.creneau.date,
            "heure": rdv.creneau.heure_debut,
            "patient_id": rdv.patient_id,
            "patient_nom": rdv.patient.nom,
            "patient_prenom": rdv.patient.prenom,
            "motif": rdv.motif,
            "statut": rdv.statut,
        }
        for rdv in prochains_rendez_vous(db, utilisateur.id, limite, apres)
    ]


@router.get("/patients", response_model=list[PatientMedecinResume])
def mes_patients(
    recherche: str | None = None,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.MEDECIN)),
):
    return patients_medecin(db, utilisateur.id, recherche)
