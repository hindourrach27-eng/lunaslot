"""Stratégie d'annulation des rendez-vous.

Le pattern Stratégie permet de choisir la politique d'annulation selon le rôle
de l'utilisateur sans mélanger les règles du patient et de la secrétaire.
La règle RG4 autorise le patient à annuler plus de 24 heures avant le rendez-
vous, tandis que la secrétaire peut annuler sans limite de délai.
"""

from abc import ABC, abstractmethod
from datetime import datetime, timedelta

from app.models.enums import RoleUtilisateur, StatutRDV
from app.models.utilisateur import Utilisateur


class PolitiqueAnnulation(ABC):
    """Définit la décision d'une politique d'annulation."""

    @abstractmethod
    def peut_annuler(self, rdv: object, maintenant: datetime) -> bool:
        """Indique si le rendez-vous peut être annulé à cet instant."""


class AnnulationPatient(PolitiqueAnnulation):
    """Politique RG4 : le patient annule uniquement plus de 24 h avant."""

    def peut_annuler(self, rdv: object, maintenant: datetime) -> bool:
        if rdv.statut != StatutRDV.CONFIRME:
            return False
        debut = datetime.combine(
            rdv.creneau.date,
            rdv.creneau.heure_debut,
            tzinfo=maintenant.tzinfo,
        )
        return debut - maintenant > timedelta(hours=24)


class AnnulationSecretaire(PolitiqueAnnulation):
    """Politique RG4 : la secrétaire n'a pas de limite de délai."""

    def peut_annuler(self, rdv: object, maintenant: datetime) -> bool:
        return rdv.statut == StatutRDV.CONFIRME


def politique_pour(utilisateur: Utilisateur) -> PolitiqueAnnulation:
    """Retourne la stratégie d'annulation correspondant au rôle."""

    if utilisateur.role == RoleUtilisateur.PATIENT:
        return AnnulationPatient()
    if utilisateur.role == RoleUtilisateur.SECRETAIRE:
        return AnnulationSecretaire()
    raise ValueError("Rôle non autorisé.")
