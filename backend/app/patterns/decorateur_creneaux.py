"""Décorateurs pour filtrer les créneaux sans modifier la liste d'origine.

Le pattern Décorateur permet d'ajouter progressivement des filtres à une
liste de créneaux. Chaque décorateur contient une autre ``ListeCreneaux`` et
filtre le résultat de sa méthode ``elements``.
"""

from abc import ABC, abstractmethod
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.creneau import Creneau

FUSEAU_CABINET = ZoneInfo("Africa/Casablanca")


class ListeCreneaux(ABC):
    """Interface d'une source de créneaux."""

    @abstractmethod
    def elements(self) -> list[Creneau]:
        """Retourne les créneaux de la liste."""


class ListeCreneauxMedecin(ListeCreneaux):
    """Liste tous les créneaux d'un médecin sur une période donnée."""

    def __init__(
        self,
        session: Session,
        medecin_id: int,
        debut: date,
        fin: date,
    ) -> None:
        self.session = session
        self.medecin_id = medecin_id
        self.debut = debut
        self.fin = fin

    def elements(self) -> list[Creneau]:
        return list(
            self.session.scalars(
                select(Creneau)
                .where(
                    Creneau.medecin_id == self.medecin_id,
                    Creneau.date.between(self.debut, self.fin),
                )
                .order_by(Creneau.date, Creneau.heure_debut)
            ).all()
        )


class DecorateurListeCreneaux(ListeCreneaux, ABC):
    """Classe de base des décorateurs de listes de créneaux."""

    def __init__(self, liste: ListeCreneaux) -> None:
        self.liste = liste


class SansCreneauxPasses(DecorateurListeCreneaux):
    """Retire les créneaux dont l'heure de début est déjà passée."""

    def elements(self) -> list[Creneau]:
        maintenant = datetime.now(FUSEAU_CABINET)
        return [
            creneau
            for creneau in self.liste.elements()
            if datetime.combine(
                creneau.date,
                creneau.heure_debut,
                tzinfo=FUSEAU_CABINET,
            )
            > maintenant
        ]


class SansCreneauxBloques(DecorateurListeCreneaux):
    """Retire les créneaux bloqués."""

    def elements(self) -> list[Creneau]:
        return [creneau for creneau in self.liste.elements() if not creneau.est_bloque]


class SansCreneauxReserves(DecorateurListeCreneaux):
    """Retire les créneaux déjà réservés."""

    def elements(self) -> list[Creneau]:
        return [creneau for creneau in self.liste.elements() if not creneau.est_reserve]
