from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.schemas.rendez_vous import (
    DeplacementRendezVous,
    PriseRendezVous,
    RendezVousResume,
)
from app.securite import exiger_roles, get_utilisateur_connecte
from app.services.service_rendez_vous import (
    annuler_rendez_vous,
    deplacer_rendez_vous,
    marquer_absent,
    mes_rendez_vous,
    prendre_rendez_vous,
)

router = APIRouter(prefix="/api/rendez-vous", tags=["Rendez-vous"])


@router.post("", status_code=201)
def prendre(
    donnees: PriseRendezVous,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.PATIENT, RoleUtilisateur.SECRETAIRE)),
):
    patient_id = donnees.patient_id if utilisateur.role == RoleUtilisateur.SECRETAIRE else utilisateur.id
    if patient_id is None:
        from app.services.exceptions import ErreurMetier

        raise ErreurMetier("Le patient_id est obligatoire pour une secrétaire.")
    return prendre_rendez_vous(db, patient_id, donnees.creneau_id, donnees.motif)


@router.get("/mes-rendez-vous", response_model=list[RendezVousResume])
def mes_rendez_vous_route(
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.PATIENT)),
):
    return mes_rendez_vous(db, utilisateur.id)


@router.patch("/{rdv_id}/annuler")
def annuler(
    rdv_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.PATIENT, RoleUtilisateur.SECRETAIRE)),
):
    return annuler_rendez_vous(db, rdv_id, utilisateur)


@router.patch("/{rdv_id}/deplacer")
def deplacer(
    rdv_id: int,
    donnees: DeplacementRendezVous,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    return deplacer_rendez_vous(db, rdv_id, donnees.nouveau_creneau_id)


@router.patch("/{rdv_id}/absent")
def absent(
    rdv_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    return marquer_absent(db, rdv_id)
