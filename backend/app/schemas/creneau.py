from datetime import date, time

from pydantic import BaseModel, ConfigDict, Field


class GenerationCreneaux(BaseModel):
    medecin_id: int = Field(gt=0)
    date_debut: date
    date_fin: date
    matin: bool = True
    apres_midi: bool = True


class BlocageCreneau(BaseModel):
    raison: str = Field(min_length=1, max_length=255)


class CreneauGrille(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    medecin_id: int
    date: date
    heure_debut: time
    heure_fin: time
    est_reserve: bool
    est_bloque: bool
    raison_blocage: str | None = None
    patient_nom: str | None = None
    patient_prenom: str | None = None
