from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.schemas.auth import (
    ConnexionEntree,
    InscriptionPatient,
    JetonReponse,
    UtilisateurConnecte,
    UtilisateurResume,
)
from app.securite import exiger_roles, get_utilisateur_connecte
from app.services.service_auth import connecter, inscrire_patient

router = APIRouter(prefix="/api/auth", tags=["Authentification"])


@router.post("/inscription", response_model=UtilisateurResume, status_code=201)
def inscription(donnees: InscriptionPatient, db: Session = Depends(get_db)):
    return inscrire_patient(db, donnees)


@router.post("/connexion", response_model=JetonReponse)
def connexion(donnees: ConnexionEntree, db: Session = Depends(get_db)):
    token, utilisateur = connecter(db, donnees)
    return {"access_token": token, "utilisateur": utilisateur}


@router.get("/moi", response_model=UtilisateurConnecte)
def moi(utilisateur=Depends(get_utilisateur_connecte)):
    return utilisateur
