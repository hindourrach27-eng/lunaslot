"""Types de colonnes compatibles avec SQLite et Oracle 21c."""

from datetime import datetime, time

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.oracle import TIMESTAMP
from sqlalchemy.types import TypeDecorator


class HeureTexte(TypeDecorator):
    """Heure stockée en texte « HH:MM » (Oracle n'a pas de type TIME)."""

    impl = String(5)
    cache_ok = True

    def process_bind_param(self, valeur, dialect):
        if valeur is None:
            return None
        if isinstance(valeur, str):
            return valeur[:5]
        return valeur.strftime("%H:%M")

    def process_result_value(self, valeur, dialect):
        if valeur is None:
            return None
        if isinstance(valeur, time):
            return valeur
        return datetime.strptime(valeur[:5], "%H:%M").time()


# Date et heure : DATETIME en SQLite, TIMESTAMP en Oracle.
Horodatage = DateTime().with_variant(TIMESTAMP(), "oracle")
