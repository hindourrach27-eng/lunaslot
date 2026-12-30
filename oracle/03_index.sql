-- LunaSlot : un seul rendez-vous CONFIRME par creneau (RG2)

CREATE UNIQUE INDEX uq_rdv_creneau_confirme
ON rendez_vous (CASE WHEN statut = 'CONFIRME' THEN creneau_id END);