from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.medecin import Medecin


def lister_medecins(db: Session, specialite: str | None = None) -> list[Medecin]:
    requete = select(Medecin).order_by(Medecin.nom, Medecin.prenom)
    if specialite:
        requete = requete.where(Medecin.specialite.ilike(f"%{specialite}%"))
    return list(db.scalars(requete).all())
