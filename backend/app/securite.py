from datetime import datetime, timedelta
from typing import Any

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.enums import RoleUtilisateur
from app.models.utilisateur import Utilisateur

ALGORITHME_JWT = "HS256"
scheme_bearer = HTTPBearer(auto_error=False)


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    return bcrypt.hashpw(mot_de_passe.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verifier_mot_de_passe(mot_de_passe: str, mot_de_passe_hash: str) -> bool:
    return bcrypt.checkpw(
        mot_de_passe.encode("utf-8"),
        mot_de_passe_hash.encode("utf-8"),
    )


def creer_jeton(utilisateur_id: int, role: str) -> str:
    maintenant = datetime.utcnow()
    payload = {
        "sub": str(utilisateur_id),
        "role": role,
        "iat": maintenant,
        "exp": maintenant + timedelta(minutes=settings.jwt_expiration_minutes),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHME_JWT)


def lire_jeton(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHME_JWT])


def get_utilisateur_connecte(
    identifiants: HTTPAuthorizationCredentials | None = Depends(scheme_bearer),
    db: Session = Depends(get_db),
) -> Utilisateur:
    if identifiants is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentification requise.")
    try:
        contenu = lire_jeton(identifiants.credentials)
        utilisateur_id = int(contenu["sub"])
    except (KeyError, TypeError, ValueError, jwt.InvalidTokenError) as erreur:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Jeton invalide.") from erreur
    utilisateur = db.scalar(select(Utilisateur).where(Utilisateur.id == utilisateur_id))
    if utilisateur is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Utilisateur introuvable.")
    return utilisateur


def exiger_roles(*roles: RoleUtilisateur):
    def dependance(
        utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
    ) -> Utilisateur:
        if utilisateur.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Rôle non autorisé.")
        return utilisateur

    return dependance
