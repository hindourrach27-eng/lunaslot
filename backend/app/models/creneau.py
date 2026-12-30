from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import Boolean, Date, ForeignKey, Index, String, Time, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

FUSEAU_CABINET = ZoneInfo("Africa/Casablanca")


class Creneau(Base):
    __tablename__ = "creneaux"
    __table_args__ = (
        UniqueConstraint("medecin_id", "date", "heure_debut"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    medecin_id: Mapped[int] = mapped_column(ForeignKey("medecins.id"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    heure_debut: Mapped[time] = mapped_column(Time, nullable=False)
    heure_fin: Mapped[time] = mapped_column(Time, nullable=False)
    est_reserve: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    est_bloque: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    raison_blocage: Mapped[str | None] = mapped_column(String(255), nullable=True)

    medecin: Mapped["Medecin"] = relationship(back_populates="creneaux")
    rendez_vous: Mapped[list["RendezVous"]] = relationship(back_populates="creneau")

    @property
    def patient_nom(self) -> str | None:
        rendez_vous = next(
            (rdv for rdv in self.rendez_vous if rdv.statut.value == "CONFIRME"),
            None,
        )
        return rendez_vous.patient.nom if rendez_vous and rendez_vous.patient else None

    @property
    def patient_prenom(self) -> str | None:
        rendez_vous = next(
            (rdv for rdv in self.rendez_vous if rdv.statut.value == "CONFIRME"),
            None,
        )
        return rendez_vous.patient.prenom if rendez_vous and rendez_vous.patient else None

    def est_libre(self) -> bool:
        return not self.est_reserve and not self.est_bloque

    def reserver(self) -> None:
        if not self.est_libre():
            raise ValueError("Ce créneau n'est pas libre.")
        debut = datetime.combine(self.date, self.heure_debut, tzinfo=FUSEAU_CABINET)
        if debut <= datetime.now(FUSEAU_CABINET):
            raise ValueError("On ne peut pas réserver un créneau passé.")
        self.est_reserve = True

    def liberer(self) -> None:
        self.est_reserve = False

    def bloquer(self, raison: str) -> None:
        if self.est_reserve:
            raise ValueError("Ce créneau est réservé.")
        self.est_bloque = True
        self.raison_blocage = raison

    def debloquer(self) -> None:
        self.est_bloque = False
        self.raison_blocage = None


from app.models.medecin import Medecin
from app.models.rendez_vous import RendezVous
