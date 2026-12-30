from pydantic import BaseModel, ConfigDict, Field


class MedecinResume(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    prenom: str
    specialite: str


class FiltreMedecins(BaseModel):
    specialite: str | None = Field(default=None, min_length=1)
