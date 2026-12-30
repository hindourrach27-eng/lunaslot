from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.utilisateur import Utilisateur


class Medecin(Utilisateur):
    __tablename__ = "medecins"

    id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"), primary_key=True)
    specialite: Mapped[str] = mapped_column(String(150), nullable=False)

    creneaux: Mapped[list["Creneau"]] = relationship(back_populates="medecin")

    __mapper_args__ = {"polymorphic_identity": "MEDECIN"}


from app.models.creneau import Creneau
