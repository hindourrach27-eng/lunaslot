"""Fabrique des utilisateurs LunaSlot."""

from collections.abc import Mapping
from typing import Any

from app.models.enums import RoleUtilisateur
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.secretaire import Secretaire
from app.models.utilisateur import Utilisateur
from app.securite import hacher_mot_de_passe


class FabriqueUtilisateur:
    """Implémente le pattern Factory Method pour créer les utilisateurs.

    La méthode ``creer`` centralise la construction d'un Patient, d'un
    Medecin ou d'une Secretaire. Elle retourne un objet Python non enregistré
    en base de données et applique le hachage du mot de passe lorsqu'il est
    fourni. Une erreur explicite est levée si le rôle ou une donnée obligatoire
    est invalide.
    """

    @staticmethod
    def creer(
        role: RoleUtilisateur | str,
        donnees: Mapping[str, Any] | object,
    ) -> Utilisateur:
        try:
            role_utilisateur = (
                role if isinstance(role, RoleUtilisateur) else RoleUtilisateur(role)
            )
        except ValueError as erreur:
            raise ValueError(f"Rôle utilisateur inconnu : {role}.") from erreur

        def valeur(nom: str, obligatoire: bool = True) -> Any:
            if isinstance(donnees, Mapping):
                resultat = donnees.get(nom)
            else:
                resultat = getattr(donnees, nom, None)
            if obligatoire and (resultat is None or resultat == ""):
                raise ValueError(f"La donnée obligatoire « {nom} » est manquante.")
            return resultat

        champs = {
            "nom": valeur("nom"),
            "prenom": valeur("prenom"),
            "email": valeur("email", obligatoire=False),
            "telephone": valeur("telephone"),
            "role": role_utilisateur,
        }
        mot_de_passe = valeur("mot_de_passe", obligatoire=False)
        champs["mot_de_passe_hash"] = (
            hacher_mot_de_passe(mot_de_passe) if mot_de_passe else None
        )

        if role_utilisateur == RoleUtilisateur.PATIENT:
            return Patient(
                **champs,
                date_naissance=valeur("date_naissance"),
                adresse=valeur("adresse", obligatoire=False),
            )
        if role_utilisateur == RoleUtilisateur.MEDECIN:
            return Medecin(
                **champs,
                specialite=valeur("specialite"),
            )
        if role_utilisateur == RoleUtilisateur.SECRETAIRE:
            return Secretaire(**champs)
        raise ValueError(f"Rôle utilisateur inconnu : {role}.")
