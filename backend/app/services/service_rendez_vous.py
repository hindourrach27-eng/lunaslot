from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.models.creneau import Creneau
from app.models.enums import RoleUtilisateur, StatutRDV
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.rendez_vous import RendezVous
from app.models.utilisateur import Utilisateur
from app.patterns.decorateur_creneaux import (
    ListeCreneauxMedecin,
    SansCreneauxBloques,
    SansCreneauxPasses,
    SansCreneauxReserves,
)
from app.patterns.observateur import Evenement, attacher_observateurs
from app.patterns.strategie_annulation import AnnulationPatient, politique_pour
from app.services.exceptions import ErreurMetier

MESSAGE_CRENEAU_PRIS = "Ce créneau vient d'être réservé, veuillez en choisir un autre."
FUSEAU_CABINET = ZoneInfo("Africa/Casablanca")


def get_creneaux_libres(
    db: Session,
    medecin_id: int,
    debut: date,
    fin: date,
) -> list[Creneau]:
    if not db.get(Medecin, medecin_id):
        raise ErreurMetier("Médecin introuvable.", 404)
    liste = SansCreneauxReserves(
        SansCreneauxBloques(
            SansCreneauxPasses(
                ListeCreneauxMedecin(db, medecin_id, debut, fin)
            )
        )
    )
    return liste.elements()


def prendre_rendez_vous(
    db: Session,
    patient_id: int,
    creneau_id: int,
    motif: str,
) -> RendezVous:
    creneau = db.get(Creneau, creneau_id)
    if creneau is None:
        raise ErreurMetier("Créneau introuvable.", 404)
    if not db.get(Patient, patient_id):
        raise ErreurMetier("Patient introuvable.", 404)
    if not creneau.est_libre():
        raise ErreurMetier(MESSAGE_CRENEAU_PRIS, 409)
    debut = datetime.combine(
        creneau.date,
        creneau.heure_debut,
        tzinfo=FUSEAU_CABINET,
    )
    if debut <= datetime.now(FUSEAU_CABINET):
        raise ErreurMetier("On ne peut pas réserver un créneau passé.")
    rendez_vous = RendezVous(
        patient_id=patient_id,
        creneau_id=creneau_id,
        motif=motif,
        statut=StatutRDV.CONFIRME,
    )
    attacher_observateurs(rendez_vous)
    db.add(rendez_vous)
    creneau.est_reserve = True
    try:
        db.commit()
    except IntegrityError as erreur:
        db.rollback()
        raise ErreurMetier(MESSAGE_CRENEAU_PRIS, 409) from erreur
    db.refresh(rendez_vous)
    rendez_vous.notifier_all_obs(Evenement.CREE)
    return rendez_vous


def annuler_rendez_vous(
    db: Session,
    rdv_id: int,
    utilisateur: Utilisateur,
) -> RendezVous:
    rdv = _charger_rdv(db, rdv_id)
    if rdv.statut != StatutRDV.CONFIRME:
        raise ErreurMetier("Seul un rendez-vous confirmé peut être annulé.")
    try:
        politique = politique_pour(utilisateur)
    except ValueError as erreur:
        raise ErreurMetier("Rôle non autorisé.", 403) from erreur
    if utilisateur.role == RoleUtilisateur.PATIENT:
        if rdv.patient_id != utilisateur.id:
            raise ErreurMetier("Vous ne pouvez annuler que vos propres rendez-vous.", 403)
    maintenant = datetime.now(FUSEAU_CABINET)
    if not politique.peut_annuler(rdv, maintenant):
        raise ErreurMetier("Ce rendez-vous ne peut plus être annulé moins de 24 h avant.", 400)
    rdv.annuler()
    db.commit()
    return rdv


def deplacer_rendez_vous(
    db: Session,
    rdv_id: int,
    nouveau_creneau_id: int,
) -> RendezVous:
    rdv = _charger_rdv(db, rdv_id)
    nouveau = db.get(Creneau, nouveau_creneau_id)
    if nouveau is None:
        raise ErreurMetier("Nouveau créneau introuvable.", 404)
    if rdv.statut != StatutRDV.CONFIRME:
        raise ErreurMetier("Seul un rendez-vous confirmé peut être déplacé.")
    if nouveau.medecin_id != rdv.creneau.medecin_id:
        raise ErreurMetier("Le nouveau créneau doit appartenir au même médecin.")
    if not nouveau.est_libre():
        raise ErreurMetier(MESSAGE_CRENEAU_PRIS, 409)
    if datetime.combine(
        nouveau.date,
        nouveau.heure_debut,
        tzinfo=FUSEAU_CABINET,
    ) <= datetime.now(FUSEAU_CABINET):
        raise ErreurMetier("On ne peut pas réserver un créneau passé.")
    rdv.deplacer(nouveau)
    try:
        db.commit()
    except IntegrityError as erreur:
        db.rollback()
        raise ErreurMetier(MESSAGE_CRENEAU_PRIS, 409) from erreur
    db.refresh(rdv)
    return rdv


def marquer_absent(db: Session, rdv_id: int) -> RendezVous:
    rdv = _charger_rdv(db, rdv_id)
    debut = datetime.combine(
        rdv.creneau.date,
        rdv.creneau.heure_debut,
        tzinfo=FUSEAU_CABINET,
    )
    if datetime.now(FUSEAU_CABINET) < debut:
        raise ErreurMetier("Le rendez-vous ne peut être marqué absent qu'après son heure de début.")
    try:
        rdv.marquer_absent()
    except ValueError as erreur:
        raise ErreurMetier(str(erreur)) from erreur
    db.commit()
    return rdv


def mes_rendez_vous(db: Session, patient_id: int) -> list[dict[str, object]]:
    rdvs = list(
        db.scalars(
            select(RendezVous)
            .options(joinedload(RendezVous.creneau).joinedload(Creneau.medecin))
            .where(RendezVous.patient_id == patient_id)
        ).unique().all()
    )
    rdvs.sort(key=lambda rdv: (rdv.creneau.date, rdv.creneau.heure_debut))
    return [
        {
            "id": rdv.id,
            "medecin_id": rdv.creneau.medecin_id,
            "medecin_nom": rdv.creneau.medecin.nom,
            "medecin_prenom": rdv.creneau.medecin.prenom,
            "specialite": rdv.creneau.medecin.specialite,
            "date": rdv.creneau.date,
            "heure_debut": rdv.creneau.heure_debut,
            "heure_fin": rdv.creneau.heure_fin,
            "motif": rdv.motif,
            "statut": rdv.statut,
            "annulable": AnnulationPatient().peut_annuler(
                rdv,
                datetime.now(FUSEAU_CABINET),
            ),
        }
        for rdv in rdvs
    ]


def _charger_rdv(db: Session, rdv_id: int) -> RendezVous:
    rdv = db.scalar(
        select(RendezVous)
        .options(joinedload(RendezVous.creneau))
        .where(RendezVous.id == rdv_id)
    )
    if rdv is None:
        raise ErreurMetier("Rendez-vous introuvable.", 404)
    attacher_observateurs(rdv)
    return rdv
