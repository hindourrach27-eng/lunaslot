from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import Enum, ForeignKey, Index, Sequence, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import StatutRDV
from app.patterns.observateur import Evenement, Observe
from app.patterns.strategie_annulation import AnnulationPatient
from app.types_colonnes import Horodatage

FUSEAU_CABINET = ZoneInfo("Africa/Casablanca")


class RendezVous(Base, Observe):
    __tablename__ = "rendez_vous"
    __table_args__ = (
        # RG2 : un seul rendez-vous CONFIRME par créneau (SQLite et Oracle).
        Index(
            "uq_rdv_creneau_confirme",
            text("CASE WHEN statut = 'CONFIRME' THEN creneau_id END"),
            unique=True,
        ),
    )

    id: Mapped[int] = mapped_column(Sequence("seq_rendez_vous"), primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), nullable=False)
    creneau_id: Mapped[int] = mapped_column(ForeignKey("creneaux.id"), nullable=False)
    motif: Mapped[str] = mapped_column(String(500), nullable=False)
    date_creation: Mapped[datetime] = mapped_column(
        Horodatage,
        default=lambda: datetime.now(FUSEAU_CABINET).replace(tzinfo=None),
        nullable=False,
    )
    statut: Mapped[StatutRDV] = mapped_column(
        Enum(StatutRDV, native_enum=False),
        nullable=False,
        default=StatutRDV.CONFIRME,
    )

    patient: Mapped["Patient"] = relationship(back_populates="rendez_vous")
    creneau: Mapped["Creneau"] = relationship(back_populates="rendez_vous")
    consultation: Mapped["Consultation | None"] = relationship(
        back_populates="rendez_vous",
        uselist=False,
    )

    def annuler(self) -> None:
        if self.statut != StatutRDV.CONFIRME:
            raise ValueError("Seul un rendez-vous confirmé peut être annulé.")
        self.statut = StatutRDV.ANNULE
        self.notifier_all_obs(Evenement.ANNULE)

    def deplacer(self, nouveau_creneau: "Creneau") -> None:
        if self.statut != StatutRDV.CONFIRME:
            raise ValueError("Seul un rendez-vous confirmé peut être déplacé.")
        ancien_creneau = self.creneau
        self.creneau_id = nouveau_creneau.id
        self.creneau = nouveau_creneau
        self.notifier_all_obs(
            Evenement.DEPLACE,
            ancien_creneau=ancien_creneau,
            nouveau_creneau=nouveau_creneau,
        )

    def terminer(self) -> None:
        if self.statut != StatutRDV.CONFIRME:
            raise ValueError("Seul un rendez-vous confirmé peut être terminé.")
        self.statut = StatutRDV.TERMINE
        self.notifier_all_obs(Evenement.TERMINE)

    def marquer_absent(self) -> None:
        if self.statut != StatutRDV.CONFIRME:
            raise ValueError("Seul un rendez-vous confirmé peut être marqué absent.")
        self.statut = StatutRDV.ABSENT
        self.notifier_all_obs(Evenement.ABSENT)

    def est_annulable_par_patient(self) -> bool:
        return AnnulationPatient().peut_annuler(
            self,
            datetime.now(FUSEAU_CABINET),
        )


from app.models.consultation import Consultation
from app.models.creneau import Creneau
from app.models.patient import Patient
