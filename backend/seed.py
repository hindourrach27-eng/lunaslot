import argparse
from datetime import date, datetime, time, timedelta
from pathlib import Path
from shutil import copy2

from sqlalchemy import delete

from app.database import Base, SessionLocal, engine
from app.models import Consultation, Creneau, Medecin, Patient, RendezVous, Secretaire, Utilisateur
from app.models.enums import RoleUtilisateur, StatutRDV
from app.patterns.fabrique_utilisateur import FabriqueUtilisateur

MOT_DE_PASSE_DEMO = "Demo1234!"


def prochain_jour_ouvrable(jour: date) -> date:
    while jour.weekday() >= 5:
        jour += timedelta(days=1)
    return jour


def creer_creneaux(medecin: Medecin, debut: date, fin: date) -> list[Creneau]:
    creneaux = []
    jour = debut
    while jour <= fin:
        if jour.weekday() < 5:
            for debut_plage, fin_plage in ((time(9), time(12)), (time(14), time(18))):
                heure = debut_plage
                while heure < fin_plage:
                    fin_creneau = (
                        datetime.combine(jour, heure) + timedelta(minutes=30)
                    ).time()
                    creneaux.append(
                        Creneau(
                            medecin=medecin,
                            date=jour,
                            heure_debut=heure,
                            heure_fin=fin_creneau,
                        )
                    )
                    heure = fin_creneau
        jour += timedelta(days=1)
    return creneaux


def creer_utilisateurs() -> tuple[Secretaire, list[Medecin], list[Patient]]:
    secretaire = FabriqueUtilisateur.creer(
        RoleUtilisateur.SECRETAIRE,
        {
            "nom": "Berrada",
            "prenom": "Nadia",
            "email": "nadia.berrada@medislot.ma",
            "mot_de_passe": MOT_DE_PASSE_DEMO,
            "telephone": "0600000001",
        },
    )
    medecins = [
        FabriqueUtilisateur.creer(
            RoleUtilisateur.MEDECIN,
            {
                "nom": "Benali",
                "prenom": "Amina",
                "email": "amina.benali@medislot.ma",
                "mot_de_passe": MOT_DE_PASSE_DEMO,
                "telephone": "0600000002",
                "specialite": "Cardiologie",
            },
        ),
        FabriqueUtilisateur.creer(
            RoleUtilisateur.MEDECIN,
            {
                "nom": "El Idrissi",
                "prenom": "Youssef",
                "email": "youssef.elidrissi@medislot.ma",
                "mot_de_passe": MOT_DE_PASSE_DEMO,
                "telephone": "0600000003",
                "specialite": "Pédiatrie",
            },
        ),
        FabriqueUtilisateur.creer(
            RoleUtilisateur.MEDECIN,
            {
                "nom": "Tazi",
                "prenom": "Salma",
                "email": "salma.tazi@medislot.ma",
                "mot_de_passe": MOT_DE_PASSE_DEMO,
                "telephone": "0600000004",
                "specialite": "Médecine générale",
            },
        ),
    ]
    donnees_patients = [
        ("Alaoui", "Karim", "karim.alaoui@medislot.ma", "0612345678", date(1990, 1, 15)),
        ("Bennani", "Sara", "sara.bennani@medislot.ma", "0612345679", date(1988, 4, 20)),
        ("Chraibi", "Omar", "omar.chraibi@medislot.ma", "0612345670", date(1995, 7, 10)),
        ("Fassi", "Leila", "leila.fassi@medislot.ma", "0612345671", date(1992, 9, 5)),
        ("Ouazzani", "Mehdi", "mehdi.ouazzani@medislot.ma", "0612345672", date(1985, 12, 1)),
    ]
    patients = [
        FabriqueUtilisateur.creer(
            RoleUtilisateur.PATIENT,
            {
                "nom": nom,
                "prenom": prenom,
                "email": email,
                "mot_de_passe": MOT_DE_PASSE_DEMO,
                "telephone": telephone,
                "date_naissance": date_naissance,
                "adresse": "Rabat",
            },
        )
        for nom, prenom, email, telephone, date_naissance in donnees_patients
    ]
    return secretaire, medecins, patients


MESSAGE_BASE_EXISTANTE = (
    "La base contient déjà des données. Relancez avec --force pour tout effacer "
    "et remettre les données de démonstration."
)


def sauvegarder_base() -> None:
    chemin_base = engine.url.database
    if not chemin_base or chemin_base == ":memory:":
        return

    fichier_base = Path(chemin_base)
    dossier_sauvegardes = Path("sauvegardes")
    dossier_sauvegardes.mkdir(exist_ok=True)
    horodatage = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    fichier_sauvegarde = dossier_sauvegardes / f"{fichier_base.stem}_{horodatage}.db"
    copy2(fichier_base, fichier_sauvegarde)
    print(f"Sauvegarde créée : {fichier_sauvegarde}")


def seed(force: bool = False) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Utilisateur).first() is not None:
            if not force:
                print(MESSAGE_BASE_EXISTANTE)
                return
            sauvegarder_base()

        for modele in (Consultation, RendezVous, Creneau, Patient, Medecin, Secretaire, Utilisateur):
            db.execute(delete(modele))
        secretaire, medecins, patients = creer_utilisateurs()
        db.add_all([secretaire, *medecins, *patients])
        db.flush()

        debut_semaine = date.today() - timedelta(days=date.today().weekday())
        fin_periode = debut_semaine + timedelta(days=27)
        for medecin in medecins:
            db.add_all(creer_creneaux(medecin, debut_semaine, fin_periode))
        db.flush()

        prochain_jour = prochain_jour_ouvrable(date.today())
        creaneaux = {
            (creneau.medecin_id, creneau.date, creneau.heure_debut): creneau
            for creneau in db.query(Creneau).all()
        }
        benali = medecins[0]
        creneau_termine = creaneaux[(benali.id, debut_semaine, time(9))]
        creneau_absent = creaneaux[(benali.id, debut_semaine, time(9, 30))]
        creneau_annule = creaneaux[(benali.id, debut_semaine, time(10))]
        creneau_jour = creaneaux[(benali.id, prochain_jour, time(9))]
        creneau_jour_2 = creaneaux[(benali.id, prochain_jour, time(9, 30))]
        creneau_proche = creaneaux[(benali.id, prochain_jour, time(10))]
        creneau_lointain = creaneaux[(benali.id, prochain_jour + timedelta(days=1), time(9))]

        for creneau in (
            creneau_termine,
            creneau_absent,
            creneau_jour,
            creneau_jour_2,
            creneau_proche,
            creneau_lointain,
        ):
            creneau.est_reserve = True

        rdv_termine = RendezVous(
            patient=patients[1],
            creneau=creneau_termine,
            motif="Suivi cardiologique",
            statut=StatutRDV.TERMINE,
        )
        rdv_absent = RendezVous(
            patient=patients[2],
            creneau=creneau_absent,
            motif="Contrôle",
            statut=StatutRDV.ABSENT,
        )
        rdv_annule = RendezVous(
            patient=patients[3],
            creneau=creneau_annule,
            motif="Rendez-vous annulé",
            statut=StatutRDV.ANNULE,
        )
        rendez_vous = [
            rdv_termine,
            rdv_absent,
            rdv_annule,
            RendezVous(patient=patients[0], creneau=creneau_jour, motif="Consultation du jour"),
            RendezVous(patient=patients[1], creneau=creneau_jour_2, motif="Bilan"),
            RendezVous(patient=patients[0], creneau=creneau_proche, motif="Rendez-vous bientôt"),
            RendezVous(patient=patients[0], creneau=creneau_lointain, motif="Consultation de suivi"),
        ]
        db.add_all(rendez_vous)
        db.flush()
        db.add(
            Consultation(
                rendez_vous=rdv_termine,
                date=datetime.combine(debut_semaine, time(10)),
                diagnostic="État stable",
                prescription="Poursuite du traitement",
                observations="Contrôle dans trois mois",
            )
        )
        creneaux_bloques = [
            creaneaux[(medecins[1].id, debut_semaine + timedelta(days=1), time(9))],
            creaneaux[(medecins[2].id, debut_semaine + timedelta(days=2), time(14))],
        ]
        creneaux_bloques[0].est_bloque = True
        creneaux_bloques[0].raison_blocage = "Congé"
        creneaux_bloques[1].est_bloque = True
        creneaux_bloques[1].raison_blocage = "Réunion"
        db.commit()
        print("Données de démonstration créées.")
        print(f"Comptes : {1 + len(medecins) + len(patients)}")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Créer les données de démonstration LunaSlot.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sauvegarder puis remplacer les données existantes.",
    )
    seed(force=parser.parse_args().force)
