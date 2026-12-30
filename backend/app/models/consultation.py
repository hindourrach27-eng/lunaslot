from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import ForeignKey, Sequence, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.types_colonnes import Horodatage

FUSEAU_CABINET = ZoneInfo("Africa/Casablanca")


class Consultation(Base):
    __tablename__ = "consultations"
    __table_args__ = (UniqueConstraint("rendez_vous_id"),)

    id: Mapped[int] = mapped_column(Sequence("seq_consultations"), primary_key=True)
    rendez_vous_id: Mapped[int] = mapped_column(
        ForeignKey("rendez_vous.id"),
        nullable=False,
    )
    # « date » est un mot réservé en Oracle : la colonne s'appelle date_consultation.
    date: Mapped[datetime] = mapped_column(
        "date_consultation",
        Horodatage,
        default=lambda: datetime.now(FUSEAU_CABINET).replace(tzinfo=None),
        nullable=False,
    )
    diagnostic: Mapped[str] = mapped_column(Text, nullable=False)
    prescription: Mapped[str | None] = mapped_column(Text, nullable=True)
    observations: Mapped[str | None] = mapped_column(Text, nullable=True)

    rendez_vous: Mapped["RendezVous"] = relationship(back_populates="consultation")


from app.models.rendez_vous import RendezVous
