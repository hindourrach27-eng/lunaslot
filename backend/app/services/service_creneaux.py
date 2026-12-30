from datetime import date, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.creneau import Creneau
from app.models.enums import StatutRDV
from app.models.medecin import Medecin
from app.models.rendez_vous import RendezVous
from app.schemas.creneau import GenerationCreneaux
from app.services.exceptions import ErreurMetier

PLAGES = ((time(9), time(12)), (time(14), time(18)))


def generer_creneaux(db: Session, donnees: GenerationCreneaux) -> int:
    if donnees.date_fin < donnees.date_debut:
        raise ErreurMetier("La date de fin doit être postérieure ou égale à la date de début.")
    if not db.get(Medecin, donnees.medecin_id):
        raise ErreurMetier("Médecin introuvable.", 404)
    plages = []
    if donnees.matin:
        plages.append(PLAGES[0])
    if donnees.apres_midi:
        plages.append(PLAGES[1])
    nombre = 0
    jour = donnees.date_debut
    while jour <= donnees.date_fin:
        if jour.weekday() < 5:
            existants = set(
                db.scalars(
                    select(Creneau.heure_debut).where(
                        Creneau.medecin_id == donnees.medecin_id,
                        Creneau.date == jour,
                    )
                ).all()
            )
            for debut_plage, fin_plage in plages:
                debut = debut_plage
                while debut < fin_plage:
                    fin = (datetime.combine(jour, debut) + timedelta(minutes=30)).time()
                    if debut not in existants:
                        db.add(
                            Creneau(
                                medecin_id=donnees.medecin_id,
                                date=jour,
                                heure_debut=debut,
                                heure_fin=fin,
                            )
                        )
                        nombre += 1
                    debut = fin
        jour += timedelta(days=1)
    db.commit()
    return nombre


def bloquer_creneau(db: Session, creneau_id: int, raison: str) -> Creneau:
    creneau = db.get(Creneau, creneau_id)
    if creneau is None:
        raise ErreurMetier("Créneau introuvable.", 404)
    if creneau.est_reserve:
        raise ErreurMetier(
            "Ce créneau est réservé. Annulez ou déplacez d'abord le rendez-vous depuis le planning.",
            409,
        )
    creneau.bloquer(raison)
    db.commit()
    db.refresh(creneau)
    return creneau


def debloquer_creneau(db: Session, creneau_id: int) -> Creneau:
    creneau = db.get(Creneau, creneau_id)
    if creneau is None:
        raise ErreurMetier("Créneau introuvable.", 404)
    creneau.debloquer()
    db.commit()
    db.refresh(creneau)
    return creneau


def get_grille(
    db: Session,
    medecin_id: int,
    debut: date,
    fin: date,
) -> list[Creneau]:
    if not db.get(Medecin, medecin_id):
        raise ErreurMetier("Médecin introuvable.", 404)
    return list(
        db.scalars(
            select(Creneau)
            .where(
                Creneau.medecin_id == medecin_id,
                Creneau.date.between(debut, fin),
            )
            .order_by(Creneau.date, Creneau.heure_debut)
        ).all()
    )


def planning(
    db: Session,
    date_reference: date,
    vue: str = "jour",
    medecin_id: int | None = None,
) -> list[tuple[Creneau, RendezVous | None]]:
    if vue not in {"jour", "semaine"}:
        raise ErreurMetier("La vue doit être « jour » ou « semaine ».")
    debut = date_reference
    if vue == "semaine":
        debut = date_reference - timedelta(days=date_reference.weekday())
    fin = debut + timedelta(days=6 if vue == "semaine" else 0)
    requete = (
        select(Creneau)
        .options(
            joinedload(Creneau.medecin),
            joinedload(Creneau.rendez_vous).joinedload(RendezVous.patient),
        )
        .where(Creneau.date.between(debut, fin))
        .order_by(Creneau.date, Creneau.heure_debut)
    )
    if medecin_id is not None:
        requete = requete.where(Creneau.medecin_id == medecin_id)
    creneaux = db.scalars(requete).unique().all()
    return [(creneau, _rendez_vous_a_afficher(creneau)) for creneau in creneaux]


def _rendez_vous_a_afficher(creneau: Creneau) -> RendezVous | None:
    # Le rendez-vous CONFIRME s'il existe, sinon le plus récent, sinon aucun.
    rendez_vous = list(creneau.rendez_vous)
    if not rendez_vous:
        return None
    for rdv in rendez_vous:
        if rdv.statut == StatutRDV.CONFIRME:
            return rdv
    return max(rendez_vous, key=lambda rdv: rdv.id)
