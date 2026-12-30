from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.schemas.creneau import BlocageCreneau, CreneauGrille, GenerationCreneaux
from app.schemas.planning import GenerationCreneauxReponse
from app.securite import exiger_roles
from app.services.service_creneaux import (
    bloquer_creneau,
    debloquer_creneau,
    generer_creneaux,
    get_grille,
)

router = APIRouter(prefix="/api/creneaux", tags=["Planning et créneaux"])


@router.get("", response_model=list[CreneauGrille])
def grille(
    medecin_id: int,
    debut: date,
    fin: date,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    return get_grille(db, medecin_id, debut, fin)


@router.post("/generer", response_model=GenerationCreneauxReponse)
def generer(
    donnees: GenerationCreneaux,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    return {"nombre_crees": generer_creneaux(db, donnees)}


@router.patch("/{creneau_id}/bloquer", response_model=CreneauGrille)
def bloquer(
    creneau_id: int,
    donnees: BlocageCreneau,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    return bloquer_creneau(db, creneau_id, donnees.raison)


@router.patch("/{creneau_id}/debloquer", response_model=CreneauGrille)
def debloquer(
    creneau_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    return debloquer_creneau(db, creneau_id)
