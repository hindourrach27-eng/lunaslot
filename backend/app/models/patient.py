from datetime import date

from sqlalchemy import Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.utilisateur import Utilisateur


class Patient(Utilisateur):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"), primary_key=True)
    date_naissance: Mapped[date] = mapped_column(Date, nullable=False)
    adresse: Mapped[str | None] = mapped_column(String(255), nullable=True)

    rendez_vous: Mapped[list["RendezVous"]] = relationship(back_populates="patient")

    __mapper_args__ = {"polymorphic_identity": "PATIENT"}


from app.models.rendez_vous import RendezVous
