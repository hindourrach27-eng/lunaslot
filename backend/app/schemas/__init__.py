from app.schemas.auth import (
    ConnexionEntree,
    InscriptionPatient,
    JetonReponse,
    UtilisateurConnecte,
    UtilisateurResume,
)
from app.schemas.consultation import (
    ConsultationCreation,
    ConsultationDetail,
    ConsultationResume,
)
from app.schemas.creneau import (
    BlocageCreneau,
    CreneauGrille,
    GenerationCreneaux,
)
from app.schemas.patient import PatientCreation, PatientResume
from app.schemas.medecin import MedecinResume
from app.schemas.planning import (
    GenerationCreneauxReponse,
    PlanningCreneau,
    PlanningMedecin,
)
from app.schemas.rendez_vous import (
    DeplacementRendezVous,
    PriseRendezVous,
    RendezVousPlanning,
    RendezVousResume,
)

__all__ = [
    "BlocageCreneau",
    "ConnexionEntree",
    "ConsultationCreation",
    "ConsultationDetail",
    "ConsultationResume",
    "CreneauGrille",
    "DeplacementRendezVous",
    "GenerationCreneaux",
    "GenerationCreneauxReponse",
    "InscriptionPatient",
    "JetonReponse",
    "MedecinResume",
    "PatientCreation",
    "PatientResume",
    "PriseRendezVous",
    "RendezVousPlanning",
    "RendezVousResume",
    "PlanningCreneau",
    "PlanningMedecin",
    "UtilisateurConnecte",
    "UtilisateurResume",
]
