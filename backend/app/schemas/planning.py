from datetime import date, time

from pydantic import BaseModel

from app.models.enums import StatutRDV


class PlanningCreneau(BaseModel):
    creneau_id: int
    date: date
    heure_debut: time
    heure_fin: time
    medecin_id: int
    medecin_nom: str
    medecin_prenom: str
    est_reserve: bool
    est_bloque: bool
    rendez_vous_id: int | None = None
    patient_id: int | None = None
    patient_nom: str | None = None
    patient_prenom: str | None = None
    motif: str | None = None
    statut: StatutRDV | None = None


class PlanningMedecin(BaseModel):
    rendez_vous: list[object]
    creneaux_ouverts: int
    creneaux_libres: int
    a_venir: int
    termines: int
    absents: int


class PlanningMedecinSemaine(BaseModel):
    rendez_vous: list[object]
    creneaux_ouverts: int
    creneaux_libres: int
    a_venir: int
    termines: int
    absents: int


class GenerationCreneauxReponse(BaseModel):
    nombre_crees: int
