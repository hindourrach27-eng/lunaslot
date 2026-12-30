from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import StatutRDV


class ConsultationCreation(BaseModel):
    rendez_vous_id: int = Field(gt=0)
    diagnostic: str = Field(min_length=1)
    prescription: str | None = None
    observations: str | None = None


class ConsultationResume(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rendez_vous_id: int
    date: datetime
    diagnostic: str
    prescription: str | None
    observations: str | None


class ConsultationDetail(ConsultationResume):
    patient_id: int
    patient_nom: str
    patient_prenom: str
    date_rendez_vous: date


class ConsultationHistorique(BaseModel):
    id: int
    rendez_vous_id: int
    date: date
    heure: time
    motif: str
    statut: StatutRDV
    date_consultation: datetime | None = None
    diagnostic: str | None = None
    prescription: str | None
    observations: str | None
