from datetime import date, datetime, time, timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.creneau import Creneau
from app.models.enums import RoleUtilisateur, StatutRDV
from app.models.medecin import Medecin
from app.models.rendez_vous import RendezVous
from app.schemas.auth import ConnexionEntree, InscriptionPatient
from app.schemas.consultation import ConsultationCreation
from app.schemas.creneau import BlocageCreneau, GenerationCreneaux
from app.schemas.patient import PatientCreation
from app.services.exceptions import ErreurMetier
from app.services.generation_creneaux import generer_creneaux_manquants
from app.services.service_auth import connecter, inscrire_patient
from app.services.service_consultation import (
    lire_compte_rendu,
    planning_medecin,
    realiser_consultation,
)
from app.services.service_creneaux import (
    bloquer_creneau,
    debloquer_creneau,
    generer_creneaux,
    get_grille,
    planning,
)
from app.services.service_patients import (
    enregistrer_patient,
    historique_patient,
    rechercher_patients,
)
from app.services.service_rendez_vous import (
    annuler_rendez_vous,
    deplacer_rendez_vous,
    get_creneaux_libres,
    marquer_absent,
    mes_rendez_vous,
    prendre_rendez_vous,
)
from tests.conftest import creer_creneau


def test_generation_creneaux_manquants_est_idempotente(
    db: Session, utilisateurs
) -> None:
    assert generer_creneaux_manquants(db) > 0
    assert generer_creneaux_manquants(db) == 0


def test_rg1_generation_30_minutes_semaine_et_plages(db: Session, utilisateurs, date_future: date) -> None:
    lundi = date_future - timedelta(days=date_future.weekday())
    nombre = generer_creneaux(
        db,
        GenerationCreneaux(
            medecin_id=utilisateurs["medecin"].id,
            date_debut=lundi,
            date_fin=lundi + timedelta(days=6),
            matin=True,
            apres_midi=True,
        ),
    )
    assert nombre == 70
    creneaux = get_grille(db, utilisateurs["medecin"].id, lundi, lundi + timedelta(days=6))
    assert all(
        (creneau.heure_fin.hour * 60 + creneau.heure_fin.minute)
        - (creneau.heure_debut.hour * 60 + creneau.heure_debut.minute)
        == 30
        for creneau in creneaux
    )
    assert generer_creneaux(
        db,
        GenerationCreneaux(
            medecin_id=utilisateurs["medecin"].id,
            date_debut=lundi,
            date_fin=lundi + timedelta(days=6),
        ),
    ) == 0


def test_rg2_un_seul_rdv_confirme_par_creneau(db: Session, utilisateurs, date_future: date) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date_future)
    rdv = prendre_rendez_vous(db, utilisateurs["patient"].id, creneau.id, "Contrôle")
    autre_patient = enregistrer_patient(
        db,
        PatientCreation(
            nom="Bennani",
            prenom="Sara",
            telephone="0633333333",
            date_naissance=date(1992, 2, 2),
        ),
    )
    with pytest.raises(ErreurMetier) as erreur:
        prendre_rendez_vous(db, autre_patient.id, creneau.id, "Second rendez-vous")
    assert erreur.value.code_http == 409
    assert rdv.statut == StatutRDV.CONFIRME


def test_rg3_reservation_automatique_et_message_conflit(db: Session, utilisateurs, date_future: date) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date_future)
    rdv = prendre_rendez_vous(db, utilisateurs["patient"].id, creneau.id, "Motif")
    assert rdv.statut == StatutRDV.CONFIRME
    with pytest.raises(ErreurMetier, match="vient d'être réservé"):
        prendre_rendez_vous(db, utilisateurs["patient"].id, creneau.id, "Motif")


def test_rg4_annulation_patient_24_heures_et_secretaire(db: Session, utilisateurs, date_future: date) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date_future)
    rdv = prendre_rendez_vous(db, utilisateurs["patient"].id, creneau.id, "Motif")
    annuler_rendez_vous(db, rdv.id, utilisateurs["patient"])
    assert rdv.statut == StatutRDV.ANNULE
    proche = creer_creneau(db, utilisateurs["medecin"].id, date.today(), time(9))
    proche.est_reserve = True
    rdv_proche = RendezVous(
        patient_id=utilisateurs["patient"].id,
        creneau_id=proche.id,
        motif="Urgence",
        statut=StatutRDV.CONFIRME,
    )
    db.add(rdv_proche)
    db.commit()
    with pytest.raises(ErreurMetier):
        annuler_rendez_vous(db, rdv_proche.id, utilisateurs["patient"])
    annuler_rendez_vous(db, rdv_proche.id, utilisateurs["secretaire"])
    assert rdv_proche.statut == StatutRDV.ANNULE


def test_rg5_consultation_medecin_confirme_et_date_du_jour(
    db: Session, utilisateurs
) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date.today(), time(9))
    creneau.est_reserve = True
    rdv = RendezVous(
        patient_id=utilisateurs["patient"].id,
        creneau_id=creneau.id,
        motif="Aujourd'hui",
        statut=StatutRDV.CONFIRME,
    )
    db.add(rdv)
    db.commit()
    consultation = realiser_consultation(
        db,
        utilisateurs["medecin"].id,
        ConsultationCreation(rendez_vous_id=rdv.id, diagnostic="Diagnostic"),
    )
    assert consultation.diagnostic == "Diagnostic"
    assert rdv.statut == StatutRDV.TERMINE


def test_rg6_absent_apres_heure_du_rendez_vous(db: Session, utilisateurs) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date.today(), time(9))
    creneau.est_reserve = True
    rdv = RendezVous(
        patient_id=utilisateurs["patient"].id,
        creneau_id=creneau.id,
        motif="Absent",
        statut=StatutRDV.CONFIRME,
    )
    db.add(rdv)
    db.commit()
    marquer_absent(db, rdv.id)
    assert rdv.statut == StatutRDV.ABSENT


def test_rg7_une_consultation_par_rendez_vous(db: Session, utilisateurs) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date.today(), time(9))
    creneau.est_reserve = True
    rdv = RendezVous(
        patient_id=utilisateurs["patient"].id,
        creneau_id=creneau.id,
        motif="Consultation",
        statut=StatutRDV.CONFIRME,
    )
    db.add(rdv)
    db.commit()
    donnees = ConsultationCreation(rendez_vous_id=rdv.id, diagnostic="Diagnostic")
    realiser_consultation(db, utilisateurs["medecin"].id, donnees)
    with pytest.raises(ErreurMetier) as erreur:
        realiser_consultation(db, utilisateurs["medecin"].id, donnees)
    assert erreur.value.code_http == 409


def test_rg8_creneau_appartient_a_un_seul_medecin(db: Session, utilisateurs, date_future: date) -> None:
    autre_medecin = Medecin(
        nom="El Idrissi",
        prenom="Youssef",
        telephone="0644444444",
        role=RoleUtilisateur.MEDECIN,
        specialite="Pédiatrie",
    )
    db.add(autre_medecin)
    db.commit()
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date_future)
    with pytest.raises(ErreurMetier, match="même médecin"):
        rdv = prendre_rendez_vous(db, utilisateurs["patient"].id, creneau.id, "Motif")
        deplacer_rendez_vous(db, rdv.id, creer_creneau(db, autre_medecin.id, date_future, time(10)).id)


def test_rg9_medecin_ne_voit_que_ses_consultations(db: Session, utilisateurs) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date.today(), time(9))
    creneau.est_reserve = True
    rdv = RendezVous(
        patient_id=utilisateurs["patient"].id,
        creneau_id=creneau.id,
        motif="Historique",
        statut=StatutRDV.CONFIRME,
    )
    db.add(rdv)
    db.commit()
    realiser_consultation(
        db,
        utilisateurs["medecin"].id,
        ConsultationCreation(rendez_vous_id=rdv.id, diagnostic="Historique"),
    )
    assert len(historique_patient(db, utilisateurs["medecin"], utilisateurs["patient"].id)) == 1
    resultat = planning_medecin(db, utilisateurs["medecin"].id, date.today())
    assert resultat["termines"] == 1
    assert resultat["creneaux_ouverts"] == 1
    assert resultat["creneaux_libres"] == 0


def test_transitions_interdites_annuler_rdv_termine(db: Session, utilisateurs) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date.today(), time(9))
    rdv = RendezVous(
        patient_id=utilisateurs["patient"].id,
        creneau_id=creneau.id,
        motif="Terminé",
        statut=StatutRDV.TERMINE,
    )
    db.add(rdv)
    db.commit()
    with pytest.raises(ErreurMetier):
        annuler_rendez_vous(db, rdv.id, utilisateurs["secretaire"])


def test_blocage_creneau_reserve_refuse_avec_409(db: Session, utilisateurs, date_future: date) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date_future)
    prendre_rendez_vous(db, utilisateurs["patient"].id, creneau.id, "Motif")
    with pytest.raises(ErreurMetier) as erreur:
        bloquer_creneau(db, creneau.id, "Réunion")
    assert erreur.value.code_http == 409


def test_planning_affiche_le_rdv_confirme_apres_annulation_et_reprise(
    db: Session, utilisateurs, date_future: date
) -> None:
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date_future)
    ancien = prendre_rendez_vous(db, utilisateurs["patient"].id, creneau.id, "Premier")
    annuler_rendez_vous(db, ancien.id, utilisateurs["secretaire"])
    nouveau = prendre_rendez_vous(db, utilisateurs["patient"].id, creneau.id, "Second")
    db.expire_all()
    resultat = dict(
        (c.id, rdv) for c, rdv in planning(db, date_future, "jour")
    )
    assert resultat[creneau.id] is not None
    assert resultat[creneau.id].id == nouveau.id
    assert resultat[creneau.id].statut == StatutRDV.CONFIRME


def test_services_auth_patients_grille_planning_et_mes_rdv(
    db: Session, utilisateurs, date_future: date
) -> None:
    donnees = InscriptionPatient(
        nom="Fassi",
        prenom="Leila",
        email="leila@example.com",
        telephone="0655555555",
        date_naissance=date(1995, 5, 5),
        mot_de_passe="MotDePasse123!",
    )
    patient = inscrire_patient(db, donnees)
    token, utilisateur = connecter(
        db,
        ConnexionEntree(email=donnees.email, mot_de_passe=donnees.mot_de_passe),
    )
    assert token and utilisateur.id == patient.id
    assert rechercher_patients(db, "Fassi")[0].id == patient.id
    creneau = creer_creneau(db, utilisateurs["medecin"].id, date_future)
    generer_creneaux(
        db,
        GenerationCreneaux(
            medecin_id=utilisateurs["medecin"].id,
            date_debut=date_future,
            date_fin=date_future,
            matin=False,
            apres_midi=True,
        ),
    )
    debloquer_creneau(db, creneau.id)
    assert planning(db, date_future, "jour")
    rdv = prendre_rendez_vous(db, patient.id, creneau.id, "Consultation")
    assert mes_rendez_vous(db, patient.id)[0]["id"] == rdv.id
