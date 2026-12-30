from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.schemas.creneau import CreneauGrille
from app.schemas.medecin import MedecinResume
from app.securite import exiger_roles
from app.services.service_creneaux import get_grille
from app.services.service_medecins import lister_medecins
from app.services.service_rendez_vous import get_creneaux_libres

router = APIRouter(prefix="/api/medecins", tags=["Médecins"])


@router.get("", response_model=list[MedecinResume])
def medecins(
    specialite: str | None = None,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.PATIENT, RoleUtilisateur.SECRETAIRE, RoleUtilisateur.MEDECIN)),
):
    return lister_medecins(db, specialite)


@router.get("/{medecin_id}/creneaux-libres", response_model=list[CreneauGrille])
def creneaux_libres(
    medecin_id: int,
    debut: date,
    fin: date,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.PATIENT, RoleUtilisateur.SECRETAIRE)),
):
    return get_creneaux_libres(db, medecin_id, debut, fin)
