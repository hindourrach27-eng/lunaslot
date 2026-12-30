from datetime import date

import pytest

from app.models.enums import RoleUtilisateur
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.secretaire import Secretaire
from app.patterns.fabrique_utilisateur import FabriqueUtilisateur
from app.securite import verifier_mot_de_passe


def donnees_communes() -> dict[str, object]:
    return {
        "nom": "Alaoui",
        "prenom": "Karim",
        "email": "karim@example.com",
        "telephone": "0600000000",
    }


def test_la_fabrique_cree_les_bons_types() -> None:
    patient = FabriqueUtilisateur.creer(
        RoleUtilisateur.PATIENT,
        {
            **donnees_communes(),
            "date_naissance": date(1990, 1, 1),
        },
    )
    medecin = FabriqueUtilisateur.creer(
        RoleUtilisateur.MEDECIN,
        {
            **donnees_communes(),
            "specialite": "Cardiologie",
        },
    )
    secretaire = FabriqueUtilisateur.creer(
        RoleUtilisateur.SECRETAIRE,
        donnees_communes(),
    )

    assert isinstance(patient, Patient)
    assert isinstance(medecin, Medecin)
    assert isinstance(secretaire, Secretaire)


def test_la_fabrique_hache_le_mot_de_passe() -> None:
    utilisateur = FabriqueUtilisateur.creer(
        RoleUtilisateur.PATIENT,
        {
            **donnees_communes(),
            "date_naissance": date(1990, 1, 1),
            "mot_de_passe": "MotDePasse123!",
        },
    )

    assert utilisateur.mot_de_passe_hash is not None
    assert utilisateur.mot_de_passe_hash != "MotDePasse123!"
    assert verifier_mot_de_passe("MotDePasse123!", utilisateur.mot_de_passe_hash)


def test_la_fabrique_refuse_un_role_inconnu() -> None:
    with pytest.raises(ValueError, match="Rôle utilisateur inconnu"):
        FabriqueUtilisateur.creer("ADMIN", donnees_communes())


@pytest.mark.parametrize(
    ("role", "donnees", "message"),
    [
        (
            RoleUtilisateur.PATIENT,
            donnees_communes(),
            "date_naissance",
        ),
        (
            RoleUtilisateur.MEDECIN,
            donnees_communes(),
            "specialite",
        ),
    ],
)
def test_la_fabrique_refuse_une_donnee_obligatoire_manquante(
    role: RoleUtilisateur,
    donnees: dict[str, object],
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        FabriqueUtilisateur.creer(role, donnees)
