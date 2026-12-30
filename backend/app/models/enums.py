from enum import StrEnum


class RoleUtilisateur(StrEnum):
    PATIENT = "PATIENT"
    SECRETAIRE = "SECRETAIRE"
    MEDECIN = "MEDECIN"


class StatutRDV(StrEnum):
    CONFIRME = "CONFIRME"
    TERMINE = "TERMINE"
    ANNULE = "ANNULE"
    ABSENT = "ABSENT"
