from datetime import date, time, timedelta

from app.models.enums import StatutRDV
from app.models.rendez_vous import RendezVous
from app.patterns.observateur import (
    Evenement,
    ObservateurCreneau,
    ObservateurRendezVous,
    attacher_observateurs,
)
from tests.conftest import creer_creneau


class ObservateurTest(ObservateurRendezVous):
    def __init__(self) -> None:
        self.evenements: list[Evenement] = []

    def update(self, rdv, evenement: Evenement, **contexte) -> None:
        self.evenements.append(evenement)


def creer_rdv(db, utilisateurs, heure: time = time(9)) -> RendezVous:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date.today() + timedelta(days=2), heure)
    creneau.est_reserve = True
    rdv = RendezVous(
        patient_id=utilisateurs["patient"].id,
        creneau_id=creneau.id,
        motif="Test observateur",
        statut=StatutRDV.CONFIRME,
    )
    db.add(rdv)
    db.commit()
    db.refresh(rdv)
    return rdv


def test_un_observateur_recoit_tous_les_evenements(db, utilisateurs) -> None:
    rdv = creer_rdv(db, utilisateurs)
    observateur = ObservateurTest()
    rdv.ajouter_obs(observateur)

    rdv.notifier_all_obs(Evenement.CREE)
    rdv.notifier_all_obs(Evenement.ANNULE)
    rdv.notifier_all_obs(Evenement.DEPLACE)
    rdv.notifier_all_obs(Evenement.TERMINE)
    rdv.notifier_all_obs(Evenement.ABSENT)

    assert observateur.evenements == [
        Evenement.CREE,
        Evenement.ANNULE,
        Evenement.DEPLACE,
        Evenement.TERMINE,
        Evenement.ABSENT,
    ]


def test_observateur_creneau_libere_a_l_annulation(db, utilisateurs) -> None:
    rdv = creer_rdv(db, utilisateurs)
    attacher_observateurs(rdv)

    rdv.annuler()

    assert rdv.creneau.est_reserve is False


def test_observateur_creneau_libere_ancien_et_reserve_nouveau_au_deplacement(
    db,
    utilisateurs,
) -> None:
    rdv = creer_rdv(db, utilisateurs)
    ancien = rdv.creneau
    nouveau = creer_creneau(
        db,
        utilisateurs["medecin"].id,
        date.today() + timedelta(days=3),
        time(10),
    )
    attacher_observateurs(rdv)

    rdv.deplacer(nouveau)

    assert rdv.creneau_id == nouveau.id
    assert ancien.est_reserve is False
    assert nouveau.est_reserve is True
    assert nouveau.rendez_vous == [rdv]


def test_supprimer_obs_fonctionne(db, utilisateurs) -> None:
    rdv = creer_rdv(db, utilisateurs)
    observateur = ObservateurTest()
    rdv.ajouter_obs(observateur)
    rdv.supprimer_obs(observateur)

    rdv.notifier_all_obs(Evenement.CREE)

    assert observateur.evenements == []
