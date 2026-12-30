from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PatientCreation(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=30)
    email: str | None = Field(default=None, min_length=3, max_length=255)
    date_naissance: date
    adresse: str | None = Field(default=None, max_length=255)

    @field_validator("email")
    @classmethod
    def verifier_format_email(cls, valeur: str | None) -> str | None:
        if valeur is not None and ("@" not in valeur or valeur.startswith("@") or valeur.endswith("@")):
            raise ValueError("L'adresse e-mail est invalide.")
        return valeur


class PatientResume(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    prenom: str
    telephone: str
    email: str | None = None
    date_naissance: date
    adresse: str | None = None


class PatientMedecinResume(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    age: int
    nombre_consultations: int
    derniere_consultation: datetime | None = None
    prochain_rendez_vous: date | None = None
    rendez_vous_total: int
    rendez_vous_confirmes: int
    rendez_vous_termines: int
    rendez_vous_absents: int
    rendez_vous_annules: int
