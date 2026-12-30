-- LunaSlot : transactions (COMMIT et ROLLBACK)
SET VERIFY OFF
COLUMN patient_test NEW_VALUE v_patient
COLUMN creneau_test NEW_VALUE v_creneau
SELECT id AS patient_test FROM utilisateurs
WHERE nom = 'Alaoui' AND prenom = 'Test' AND role = 'PATIENT';
SELECT MIN(id) AS creneau_test FROM vue_creneaux_libres
WHERE date_creneau > SYSDATE + 2;
PROMPT === 1. Reservation puis ROLLBACK ===
INSERT INTO rendez_vous (id, patient_id, creneau_id, motif, statut)
VALUES (seq_rendez_vous.NEXTVAL, &v_patient, &v_creneau, 'Test transaction', 'CONFIRME');
UPDATE creneaux SET est_reserve = 1 WHERE id = &v_creneau;
ROLLBACK;
SELECT est_reserve FROM creneaux WHERE id = &v_creneau;
SELECT COUNT(*) AS nb_rdv FROM rendez_vous WHERE creneau_id = &v_creneau;
PROMPT === 2. Reservation puis COMMIT ===
INSERT INTO rendez_vous (id, patient_id, creneau_id, motif, statut)
VALUES (seq_rendez_vous.NEXTVAL, &v_patient, &v_creneau, 'Test transaction', 'CONFIRME');
UPDATE creneaux SET est_reserve = 1 WHERE id = &v_creneau;
COMMIT;
SELECT est_reserve FROM creneaux WHERE id = &v_creneau;
SELECT COUNT(*) AS nb_rdv FROM rendez_vous WHERE creneau_id = &v_creneau;
PROMPT === 3. Deuxieme rendez-vous : ORA-00001 attendue ===
INSERT INTO rendez_vous (id, patient_id, creneau_id, motif, statut)
VALUES (seq_rendez_vous.NEXTVAL, &v_patient, &v_creneau, 'Doublon', 'CONFIRME');
