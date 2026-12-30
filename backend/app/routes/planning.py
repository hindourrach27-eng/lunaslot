from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.schemas.planning import PlanningCreneau
from app.securite import exiger_roles
from app.services.service_creneaux import planning

router = APIRouter(prefix="/api/planning", tags=["Planning et créneaux"])


@router.get("", response_model=list[PlanningCreneau])
def planning_cabinet(
    date_reference: date = Query(alias="date"),
    vue: str = "jour",
    medecin_id: int | None = None,
    db: Session = Depends(get_db),
    utilisateur=Depends(exiger_roles(RoleUtilisateur.SECRETAIRE)),
):
    resultat = []
    for creneau, rdv in planning(db, date_reference, vue, medecin_id):
        resultat.append(
            {
                "creneau_id": creneau.id,
                "date": creneau.date,
                "heure_debut": creneau.heure_debut,
                "heure_fin": creneau.heure_fin,
                "medecin_id": creneau.medecin_id,
                "medecin_nom": creneau.medecin.nom,
                "medecin_prenom": creneau.medecin.prenom,
                "est_reserve": creneau.est_reserve,
                "est_bloque": creneau.est_bloque,
                "rendez_vous_id": rdv.id if rdv else None,
                "patient_id": rdv.patient_id if rdv else None,
                "patient_nom": rdv.patient.nom if rdv else None,
                "patient_prenom": rdv.patient.prenom if rdv else None,
                "motif": rdv.motif if rdv else None,
                "statut": rdv.statut if rdv else None,
            }
        )
    return resultat
