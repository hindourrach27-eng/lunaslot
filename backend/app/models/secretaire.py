from app.models.enums import RoleUtilisateur
from app.models.utilisateur import Utilisateur


class Secretaire(Utilisateur):
    __mapper_args__ = {"polymorphic_identity": RoleUtilisateur.SECRETAIRE.value}
