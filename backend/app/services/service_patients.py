from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.consultation import Consultation
from app.models.enums import RoleUtilisateur
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.rendez_vous import RendezVous
from app.models.utilisateur import Utilisateur
from app.patterns.fabrique_utilisateur import FabriqueUtilisateur
from app.schemas.patient import PatientCreation
from app.services.exceptions import ErreurMetier


def rechercher_patients(db: Session, recherche: str | None = None) -> list[Patient]:
    requete = select(Patient).order_by(Patient.nom, Patient.prenom)
    if recherche:
        motif = f"%{recherche}%"
        requete = requete.where(
            or_(
                Utilisateur.nom.ilike(motif),
                Utilisateur.prenom.ilike(motif),
                Utilisateur.telephone.ilike(motif),
            )
        )
    return list(db.scalars(requete).unique().all())


def enregistrer_patient(db: Session, donnees: PatientCreation) -> Patient:
    if donnees.email and db.scalar(select(Utilisateur).where(Utilisateur.email == donnees.email)):
        raise ErreurMetier("Cette adresse e-mail est déjà utilisée.", 409)
    patient = FabriqueUtilisateur.creer(
        RoleUtilisateur.PATIENT,
        donnees.model_dump(),
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def historique_patient(
    db: Session,
    medecin: Medecin,
    patient_id: int,
) -> list[Consultation]:
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise ErreurMetier("Patient introuvable.", 404)
    if not db.scalar(
        select(RendezVous)
        .join(RendezVous.creneau)
        .where(
            RendezVous.patient_id == patient_id,
            RendezVous.creneau.has(medecin_id=medecin.id),
        )
    ):
        raise ErreurMetier("Vous ne pouvez consulter que l'historique de vos patients.", 403)
    requete = (
        select(Consultation)
        .join(Consultation.rendez_vous)
        .join(RendezVous.creneau)
        .where(
            RendezVous.patient_id == patient_id,
            RendezVous.creneau.has(medecin_id=medecin.id),
        )
        .order_by(Consultation.date.desc())
    )
    return list(db.scalars(requete).all())
