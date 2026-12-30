-- LunaSlot : les vues

-- Non modifiable sur toutes ses colonnes : vue avec jointures.
-- Seule la table a cle preservee (rendez_vous) pourrait etre mise a jour.
CREATE OR REPLACE VIEW vue_planning AS
SELECT r.id AS rdv_id, c.date_creneau, c.heure_debut,
       um.nom AS medecin_nom, up.nom AS patient_nom, up.prenom AS patient_prenom,
       r.motif, r.statut
FROM rendez_vous r
JOIN creneaux c      ON c.id  = r.creneau_id
JOIN utilisateurs um ON um.id = c.medecin_id
JOIN utilisateurs up ON up.id = r.patient_id;

-- Basee sur vue_planning : memes limites de mise a jour (jointures).
CREATE OR REPLACE VIEW vue_rdv_aujourdhui AS
SELECT *
FROM vue_planning
WHERE TRUNC(date_creneau) = TRUNC(SYSDATE);

-- Modifiable : une seule table, sans GROUP BY ni DISTINCT.
-- WITH CHECK OPTION interdit qu'une ligne modifiee sorte de la vue.
CREATE OR REPLACE VIEW vue_creneaux_libres AS
SELECT id, medecin_id, date_creneau, heure_debut, heure_fin,
       est_reserve, est_bloque
FROM creneaux
WHERE est_reserve = 0 AND est_bloque = 0
WITH CHECK OPTION;