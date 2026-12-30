from datetime import date, timedelta, time

from app.models.creneau import Creneau
from app.patterns.decorateur_creneaux import (
    ListeCreneaux,
    ListeCreneauxMedecin,
    SansCreneauxBloques,
    SansCreneauxPasses,
    SansCreneauxReserves,
)
from tests.conftest import creer_creneau


class ListeFixe(ListeCreneaux):
    def __init__(self, elements: list[Creneau]) -> None:
        self._elements = elements

    def elements(self) -> list[Creneau]:
        return self._elements


def creer_liste(db, medecin_id: int) -> list[Creneau]:
    hier = date.today() - timedelta(days=1)
    demain = date.today() + timedelta(days=1)
    passe = creer_creneau(db, medecin_id, hier)
    bloque = creer_creneau(db, medecin_id, demain, time(10))
    bloque.est_bloque = True
    reserve = creer_creneau(db, medecin_id, demain, time(11))
    reserve.est_reserve = True
    libre = creer_creneau(db, medecin_id, demain, time(12))
    db.commit()
    return [passe, bloque, reserve, libre]


def test_liste_medecin_est_triee_par_date_puis_heure(db, utilisateurs) -> None:
    elements = creer_liste(db, utilisateurs["medecin"].id)
    resultat = ListeCreneauxMedecin(
        db,
        utilisateurs["medecin"].id,
        date.today() - timedelta(days=1),
        date.today() + timedelta(days=1),
    ).elements()

    assert resultat == sorted(elements, key=lambda creneau: (creneau.date, creneau.heure_debut))


def test_sans_creneaux_passes(db, utilisateurs) -> None:
    elements = creer_liste(db, utilisateurs["medecin"].id)

    resultat = SansCreneauxPasses(ListeFixe(elements)).elements()

    assert elements[0] not in resultat
    assert resultat == elements[1:]


def test_sans_creneaux_bloques(db, utilisateurs) -> None:
    elements = creer_liste(db, utilisateurs["medecin"].id)

    resultat = SansCreneauxBloques(ListeFixe(elements)).elements()

    assert resultat == [elements[0], elements[2], elements[3]]


def test_sans_creneaux_reserves(db, utilisateurs) -> None:
    elements = creer_liste(db, utilisateurs["medecin"].id)

    resultat = SansCreneauxReserves(ListeFixe(elements)).elements()

    assert resultat == [elements[0], elements[1], elements[3]]


def test_combinaison_des_trois_decorateurs(db, utilisateurs) -> None:
    elements = creer_liste(db, utilisateurs["medecin"].id)
    liste = ListeFixe(elements)

    resultat = SansCreneauxReserves(
        SansCreneauxBloques(SansCreneauxPasses(liste))
    ).elements()

    assert resultat == [elements[3]]


def test_l_ordre_des_decorateurs_ne_change_pas_le_resultat(db, utilisateurs) -> None:
    elements = creer_liste(db, utilisateurs["medecin"].id)
    liste = ListeFixe(elements)

    resultat = SansCreneauxReserves(
        SansCreneauxBloques(SansCreneauxPasses(liste))
    ).elements()
    resultat_inverse = SansCreneauxPasses(
        SansCreneauxBloques(SansCreneauxReserves(liste))
    ).elements()

    assert resultat == resultat_inverse
