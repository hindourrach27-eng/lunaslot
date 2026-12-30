from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.creneau import Creneau
from app.models.medecin import Medecin

FUSEAU_CABINET = ZoneInfo("Africa/Casablanca")
PLAGES = ((time(9), time(12)), (time(14), time(18)))


def generer_creneaux_manquants(db: Session, semaines: int = 8) -> int:
    debut_periode = date.today()
    fin_periode = debut_periode + timedelta(weeks=semaines) - timedelta(days=1)
    maintenant = datetime.now(FUSEAU_CABINET)
    nombre = 0

    for medecin_id in db.scalars(select(Medecin.id)).all():
        jour = debut_periode
        while jour <= fin_periode:
            if jour.weekday() < 5:
                for debut_plage, fin_plage in PLAGES:
                    heure_debut = debut_plage
                    while heure_debut < fin_plage:
                        debut_datetime = datetime.combine(
                            jour, heure_debut, tzinfo=FUSEAU_CABINET
                        )
                        if debut_datetime > maintenant:
                            existe = db.scalar(
                                select(Creneau.id).where(
                                    Creneau.medecin_id == medecin_id,
                                    Creneau.date == jour,
                                    Creneau.heure_debut == heure_debut,
                                )
                            )
                            if existe is None:
                                heure_fin = (
                                    datetime.combine(jour, heure_debut)
                                    + timedelta(minutes=30)
                                ).time()
                                db.add(
                                    Creneau(
                                        medecin_id=medecin_id,
                                        date=jour,
                                        heure_debut=heure_debut,
                                        heure_fin=heure_fin,
                                    )
                                )
                                nombre += 1
                        heure_debut = (
                            datetime.combine(jour, heure_debut)
                            + timedelta(minutes=30)
                        ).time()
            jour += timedelta(days=1)

    db.commit()
    return nombre
