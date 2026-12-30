from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.consultation import Consultation
from app.models.creneau import Creneau
from app.models.enums import StatutRDV
from app.models.medecin import Medecin
from app.models.rendez_vous import RendezVous
from app.models.patient import Patient
from app.patterns.observateur import attacher_observateurs
from app.schemas.consultation import ConsultationCreation
from app.services.exceptions import ErreurMetier

FUSEAU_CABINET = ZoneInfo("Africa/Casablanca")


def planning_medecin(
    db: Session,
    medecin_id: int,
    date_reference: date,
    vue: str = "jour",
) -> dict[str, object]:
    if vue == "semaine":
        debut = date_reference - timedelta(days=date_reference.weekday())
        fin = debut + timedelta(days=4)
        rdvs = list(
            db.scalars(
                select(RendezVous)
                .join(RendezVous.creneau)
                .options(joinedload(RendezVous.patient), joinedload(RendezVous.creneau))
                .where(
                    RendezVous.creneau.has(medecin_id=medecin_id),
                    Creneau.date.between(debut, fin),
                )
                .order_by(Creneau.date, Creneau.heure_debut)
            ).unique().all()
        )
        creneaux = list(
            db.scalars(
                select(Creneau).where(
                    Creneau.medecin_id == medecin_id,
                    Creneau.date.between(debut, fin),
                )
            ).all()
        )
    else:
        rdvs = list(
            db.scalars(
                select(RendezVous)
                .join(RendezVous.creneau)
                .options(
                    joinedload(RendezVous.patient),
                    joinedload(RendezVous.creneau),
                )
                .where(
                    RendezVous.creneau.has(medecin_id=medecin_id),
                    RendezVous.creneau.has(date=date_reference),
                )
                .order_by(RendezVous.creneau_id)
            ).unique().all()
        )
        creneaux = list(
            db.scalars(
                select(Creneau).where(
                    Creneau.medecin_id == medecin_id,
                    Creneau.date == date_reference,
                )
            ).all()
        )
    creneaux_ouverts = sum(not creneau.est_bloque for creneau in creneaux)
    return {
        "rendez_vous": rdvs,
        "creneaux_ouverts": creneaux_ouverts,
        "creneaux_libres": sum(
            not creneau.est_bloque and not creneau.est_reserve
            for creneau in creneaux
        ),
        "a_venir": sum(r.statut == StatutRDV.CONFIRME for r in rdvs),
        "termines": sum(r.statut == StatutRDV.TERMINE for r in rdvs),
        "absents": sum(r.statut == StatutRDV.ABSENT for r in rdvs),
    }


def prochains_rendez_vous(
    db: Session,
    medecin_id: int,
    limite: int = 5,
    apres: date | None = None,
) -> list[RendezVous]:
    maintenant = datetime.now(FUSEAU_CABINET)
    date_minimale = max(apres or maintenant.date(), maintenant.date())
    filtre_futur = Creneau.date > date_minimale
    if date_minimale == maintenant.date():
        filtre_futur = filtre_futur | (
            (Creneau.date == date_minimale)
            & (Creneau.heure_debut > maintenant.time())
        )
    return list(
        db.scalars(
            select(RendezVous)
            .join(RendezVous.creneau)
            .options(joinedload(RendezVous.patient), joinedload(RendezVous.creneau))
            .where(
                Creneau.medecin_id == medecin_id,
                RendezVous.statut == StatutRDV.CONFIRME,
                filtre_futur,
            )
            .order_by(Creneau.date, Creneau.heure_debut)
            .limit(limite)
        ).unique().all()
    )


def patients_medecin(
    db: Session,
    medecin_id: int,
    recherche: str | None = None,
) -> list[dict[str, object]]:
    requete = (
        select(Patient)
        .join(Patient.rendez_vous)
        .join(RendezVous.creneau)
        .where(Creneau.medecin_id == medecin_id)
        .distinct()
        .order_by(Patient.nom, Patient.prenom)
    )
    if recherche:
        motif = f"%{recherche}%"
        requete = requete.where(
            or_(Patient.nom.ilike(motif), Patient.prenom.ilike(motif), Patient.telephone.ilike(motif))
        )
    patients = list(db.scalars(requete).all())
    resultat = []
    maintenant = datetime.now(FUSEAU_CABINET)
    aujourd_hui = maintenant.date()
    for patient in patients:
        rendez_vous = list(
            db.scalars(
                select(RendezVous)
                .join(RendezVous.creneau)
                .where(
                    RendezVous.patient_id == patient.id,
                    Creneau.medecin_id == medecin_id,
                )
                .order_by(Creneau.date, Creneau.heure_debut)
            ).all()
        )
        consultations = [
            rdv.consultation
            for rdv in rendez_vous
            if rdv.consultation is not None
        ]
        compteurs = {
            statut: sum(rdv.statut == statut for rdv in rendez_vous)
            for statut in StatutRDV
        }
        futurs = [
            rdv.creneau.date
            for rdv in rendez_vous
            if rdv.statut == StatutRDV.CONFIRME
            and (
                rdv.creneau.date > aujourd_hui
                or (
                    rdv.creneau.date == aujourd_hui
                    and rdv.creneau.heure_debut > maintenant.time()
                )
            )
        ]
        resultat.append(
            {
                "id": patient.id,
                "nom": patient.nom,
                "prenom": patient.prenom,
                "telephone": patient.telephone,
                "age": aujourd_hui.year - patient.date_naissance.year - (
                    (aujourd_hui.month, aujourd_hui.day)
                    < (patient.date_naissance.month, patient.date_naissance.day)
                ),
                "nombre_consultations": len(consultations),
                "derniere_consultation": max(
                    (consultation.date for consultation in consultations),
                    default=None,
                ),
                "prochain_rendez_vous": min(futurs, default=None),
                "rendez_vous_total": len(rendez_vous),
                "rendez_vous_confirmes": compteurs[StatutRDV.CONFIRME],
                "rendez_vous_termines": compteurs[StatutRDV.TERMINE],
                "rendez_vous_absents": compteurs[StatutRDV.ABSENT],
                "rendez_vous_annules": compteurs[StatutRDV.ANNULE],
            }
        )
    return resultat


def rendez_vous_patient_medecin(
    db: Session,
    medecin_id: int,
    patient_id: int,
) -> list[RendezVous]:
    if not db.get(Patient, patient_id):
        raise ErreurMetier("Patient introuvable.", 404)
    rendez_vous = list(
        db.scalars(
            select(RendezVous)
            .join(RendezVous.creneau)
            .options(
                joinedload(RendezVous.creneau),
                joinedload(RendezVous.consultation),
            )
            .where(
                RendezVous.patient_id == patient_id,
                Creneau.medecin_id == medecin_id,
            )
            .order_by(Creneau.date.desc(), Creneau.heure_debut.desc())
        ).unique().all()
    )
    if not rendez_vous:
        raise ErreurMetier("Vous ne pouvez consulter que l'historique de vos patients.", 403)
    return rendez_vous


def realiser_consultation(
    db: Session,
    medecin_id: int,
    donnees: ConsultationCreation,
) -> Consultation:
    rdv = db.scalar(
        select(RendezVous)
        .options(joinedload(RendezVous.creneau))
        .where(RendezVous.id == donnees.rendez_vous_id)
    )
    if rdv is None:
        raise ErreurMetier("Rendez-vous introuvable.", 404)
    attacher_observateurs(rdv)
    if rdv.creneau.medecin_id != medecin_id:
        raise ErreurMetier("Vous ne pouvez consulter que vos propres rendez-vous.", 403)
    if db.scalar(select(Consultation).where(Consultation.rendez_vous_id == rdv.id)):
        raise ErreurMetier("Ce rendez-vous possède déjà un compte rendu.", 409)
    if rdv.creneau.date != date.today():
        raise ErreurMetier("La consultation doit être réalisée à la date du rendez-vous.")
    if rdv.statut != StatutRDV.CONFIRME:
        raise ErreurMetier("Seul un rendez-vous confirmé peut donner lieu à une consultation.")
    consultation = Consultation(
        rendez_vous_id=rdv.id,
        diagnostic=donnees.diagnostic,
        prescription=donnees.prescription,
        observations=donnees.observations,
    )
    rdv.terminer()
    db.add(consultation)
    db.commit()
    db.refresh(consultation)
    return consultation


def lire_compte_rendu(
    db: Session,
    medecin_id: int,
    rendez_vous_id: int,
) -> Consultation:
    consultation = db.scalar(
        select(Consultation)
        .join(Consultation.rendez_vous)
        .join(RendezVous.creneau)
        .where(
            Consultation.rendez_vous_id == rendez_vous_id,
            RendezVous.creneau.has(medecin_id=medecin_id),
        )
    )
    if consultation is None:
        raise ErreurMetier("Compte rendu introuvable.", 404)
    return consultation
