from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.schemas.patient import PatientCreation, PatientResume
from app.securite import exiger_roles
from app.services.service_patients import enregistrer_patient, rechercher_patients

router = APIRouter(prefix="/api/patients", tags=["Patients"])


@router.get("", response_model=list[PatientResume])
def patients(
    recherche: str | None = None,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    return rechercher_patients(db, recherche)


@router.post("", response_model=PatientResume, status_code=201)
def nouveau_patient(
    donnees: PatientCreation,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    return enregistrer_patient(db, donnees)
