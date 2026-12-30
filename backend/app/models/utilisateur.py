from sqlalchemy import Enum, Sequence, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.enums import RoleUtilisateur


class Utilisateur(Base):
    __tablename__ = "utilisateurs"

    id: Mapped[int] = mapped_column(Sequence("seq_utilisateurs"), primary_key=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    mot_de_passe_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    telephone: Mapped[str] = mapped_column(String(30), nullable=False)
    role: Mapped[RoleUtilisateur] = mapped_column(
        Enum(RoleUtilisateur, native_enum=False),
        nullable=False,
    )

    __mapper_args__ = {
        "polymorphic_on": role,
        "polymorphic_identity": "UTILISATEUR",
    }
