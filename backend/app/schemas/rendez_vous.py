from datetime import date, datetime, time

from pydantic import BaseModel, Field

from app.models.enums import StatutRDV


class PriseRendezVous(BaseModel):
    creneau_id: int = Field(gt=0)
    motif: str = Field(min_length=1, max_length=500)
    patient_id: int | None = Field(default=None, gt=0)


class DeplacementRendezVous(BaseModel):
    nouveau_creneau_id: int = Field(gt=0)


class RendezVousResume(BaseModel):
    id: int
    medecin_id: int
    medecin_nom: str
    medecin_prenom: str
    specialite: str
    date: date
    heure_debut: time
    heure_fin: time
    motif: str
    statut: StatutRDV
    annulable: bool


class RendezVousPlanning(BaseModel):
    id: int
    creneau_id: int
    date: date
    heure_debut: time
    heure_fin: time
    patient_id: int
    patient_nom: str
    patient_prenom: str
    motif: str
    statut: StatutRDV
    date_creation: datetime
