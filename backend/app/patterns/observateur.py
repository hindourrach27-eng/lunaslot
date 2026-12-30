"""Pattern Observateur pour suivre les changements d'un rendez-vous.

Un rendez-vous notifie ses observateurs lorsqu'un événement métier survient.
Ainsi, la gestion du créneau et l'écriture du journal restent séparées du
modèle. La liste des observateurs est stockée uniquement sur l'instance
Python : elle n'est pas une colonne SQLAlchemy et est recréée à la demande
pour les objets chargés depuis la base.
"""

from abc import ABC, abstractmethod
from enum import StrEnum
import logging
from typing import Any

logger = logging.getLogger("medislot")
logger.setLevel(logging.INFO)
if not logger.handlers:
    journal_handler = logging.StreamHandler()
    journal_handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(journal_handler)
logger.propagate = False


class Evenement(StrEnum):
    CREE = "CREE"
    ANNULE = "ANNULE"
    DEPLACE = "DEPLACE"
    TERMINE = "TERMINE"
    ABSENT = "ABSENT"


class Observe:
    """Gère une liste d'observateurs conservée hors de la base de données."""

    def ajouter_obs(self, obs: "ObservateurRendezVous") -> None:
        if not hasattr(self, "_observateurs"):
            self._observateurs: list[ObservateurRendezVous] = []
        self._observateurs.append(obs)

    def supprimer_obs(self, obs: "ObservateurRendezVous") -> None:
        if not hasattr(self, "_observateurs"):
            self._observateurs = []
        if obs in self._observateurs:
            self._observateurs.remove(obs)

    def notifier_all_obs(self, evenement: Evenement, **contexte: Any) -> None:
        if not hasattr(self, "_observateurs"):
            self._observateurs = []
        for observateur in list(self._observateurs):
            observateur.update(self, evenement, **contexte)


class ObservateurRendezVous(ABC):
    """Interface appelée lorsqu'un rendez-vous change d'état."""

    @abstractmethod
    def update(self, rdv: Any, evenement: Evenement, **contexte: Any) -> None:
        """Réagit à un événement de rendez-vous."""


class ObservateurCreneau(ObservateurRendezVous):
    """Maintient l'état des créneaux liés au rendez-vous."""

    def update(self, rdv: Any, evenement: Evenement, **contexte: Any) -> None:
        if evenement == Evenement.ANNULE:
            rdv.creneau.liberer()
        elif evenement == Evenement.DEPLACE:
            ancien_creneau = contexte["ancien_creneau"]
            nouveau_creneau = contexte["nouveau_creneau"]
            ancien_creneau.liberer()
            nouveau_creneau.reserver()


class ObservateurJournal(ObservateurRendezVous):
    """Écrit les événements de rendez-vous dans le journal du back-end."""

    def update(self, rdv: Any, evenement: Evenement, **contexte: Any) -> None:
        patient = rdv.patient
        creneau = rdv.creneau
        logger.info(
            "[LunaSlot] Rendez-vous %s %s (patient %s %s, créneau du %s à %s)",
            rdv.id,
            evenement.value,
            patient.prenom,
            patient.nom,
            creneau.date.strftime("%d/%m/%Y"),
            creneau.heure_debut.strftime("%H:%M"),
        )


def attacher_observateurs(rdv: Any) -> None:
    """Attache les observateurs fonctionnels et de journal à un rendez-vous."""

    rdv.ajouter_obs(ObservateurCreneau())
    rdv.ajouter_obs(ObservateurJournal())
