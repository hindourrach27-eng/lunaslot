from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import RoleUtilisateur
from app.models.patient import Patient
from app.models.utilisateur import Utilisateur
from app.patterns.fabrique_utilisateur import FabriqueUtilisateur
from app.schemas.auth import ConnexionEntree, InscriptionPatient
from app.securite import creer_jeton, verifier_mot_de_passe
from app.services.exceptions import ErreurMetier


def inscrire_patient(db: Session, donnees: InscriptionPatient) -> Patient:
    if db.scalar(select(Utilisateur).where(Utilisateur.email == donnees.email)):
        raise ErreurMetier("Cette adresse e-mail est déjà utilisée.", 409)
    patient = FabriqueUtilisateur.creer(
        RoleUtilisateur.PATIENT,
        {
            **donnees.model_dump(),
            "email": str(donnees.email),
        },
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def connecter(db: Session, donnees: ConnexionEntree) -> tuple[str, Utilisateur]:
    utilisateur = db.scalar(select(Utilisateur).where(Utilisateur.email == donnees.email))
    if (
        utilisateur is None
        or utilisateur.mot_de_passe_hash is None
        or not verifier_mot_de_passe(donnees.mot_de_passe, utilisateur.mot_de_passe_hash)
    ):
        raise ErreurMetier("E-mail ou mot de passe incorrect.", 401)
    return creer_jeton(utilisateur.id, utilisateur.role.value), utilisateur
