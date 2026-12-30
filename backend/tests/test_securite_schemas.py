from datetime import date

import jwt
import pytest
from pydantic import ValidationError

from app.schemas.auth import InscriptionPatient
from app.securite import creer_jeton, hacher_mot_de_passe, lire_jeton, verifier_mot_de_passe


def test_hachage_et_verification_bcrypt() -> None:
    mot_de_passe = "MotDePasse123!"
    mot_de_passe_hash = hacher_mot_de_passe(mot_de_passe)
    assert mot_de_passe_hash != mot_de_passe
    assert verifier_mot_de_passe(mot_de_passe, mot_de_passe_hash)
    assert not verifier_mot_de_passe("autre", mot_de_passe_hash)


def test_jeton_jwt_contient_utilisateur_et_role() -> None:
    donnees = lire_jeton(creer_jeton(12, "PATIENT"))
    assert donnees["sub"] == "12"
    assert donnees["role"] == "PATIENT"


def test_schema_inscription_refuse_mot_de_passe_court() -> None:
    with pytest.raises(ValidationError):
        InscriptionPatient(
            nom="Nom",
            prenom="Prenom",
            email="nom@example.com",
            telephone="0600000000",
            date_naissance=date(1990, 1, 1),
            mot_de_passe="court",
        )
