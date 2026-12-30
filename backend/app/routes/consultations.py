from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.schemas.consultation import (
    ConsultationCreation,
    ConsultationHistorique,
    ConsultationResume,
)
from app.securite import exiger_roles
from app.services.service_consultation import (
    lire_compte_rendu,
    realiser_consultation,
    rendez_vous_patient_medecin,
)

router = APIRouter(prefix="/api", tags=["Consultations"])


@router.post("/consultations", response_model=ConsultationResume, status_code=201)
def consultation(
    donnees: ConsultationCreation,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.MEDECIN)),
):
    return realiser_consultation(db, utilisateur.id, donnees)


@router.get("/consultations/rendez-vous/{rendez_vous_id}", response_model=ConsultationResume)
def compte_rendu(
    rendez_vous_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.MEDECIN)),
):
    return lire_compte_rendu(db, utilisateur.id, rendez_vous_id)


@router.get("/patients/{patient_id}/historique", response_model=list[ConsultationHistorique])
def historique(
    patient_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.MEDECIN)),
):
    rendez_vous = rendez_vous_patient_medecin(db, utilisateur.id, patient_id)
    return [
        {
            "id": rdv.id,
            "rendez_vous_id": rdv.id,
            "date": rdv.creneau.date,
            "heure": rdv.creneau.heure_debut,
            "motif": rdv.motif,
            "statut": rdv.statut,
            "date_consultation": rdv.consultation.date if rdv.consultation else None,
            "diagnostic": rdv.consultation.diagnostic if rdv.consultation else None,
            "prescription": rdv.consultation.prescription if rdv.consultation else None,
            "observations": rdv.consultation.observations if rdv.consultation else None,
        }
        for rdv in rendez_vous
    ]
