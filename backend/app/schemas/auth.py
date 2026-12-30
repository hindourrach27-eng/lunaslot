from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import RoleUtilisateur


class InscriptionPatient(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    telephone: str = Field(min_length=1, max_length=30)
    date_naissance: date
    adresse: str | None = Field(default=None, max_length=255)
    mot_de_passe: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def verifier_format_email(cls, valeur: str) -> str:
        if "@" not in valeur or valeur.startswith("@") or valeur.endswith("@"):
            raise ValueError("L'adresse e-mail est invalide.")
        return valeur


class ConnexionEntree(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    mot_de_passe: str = Field(min_length=1, max_length=128)


class UtilisateurResume(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    prenom: str
    role: RoleUtilisateur


class JetonReponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    utilisateur: UtilisateurResume


class UtilisateurConnecte(UtilisateurResume):
    email: str | None = None
    telephone: str
