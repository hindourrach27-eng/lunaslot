SET SERVEROUTPUT ON

-- Bloc 1 : les rendez-vous d'un medecin (curseur)
DECLARE
    v_medecin_id NUMBER;
    CURSOR c_rdv IS
        SELECT c.date_creneau, c.heure_debut, u.nom, r.statut
        FROM rendez_vous r
        JOIN creneaux c     ON c.id = r.creneau_id
        JOIN utilisateurs u ON u.id = r.patient_id
        WHERE c.medecin_id = v_medecin_id
        ORDER BY c.date_creneau, c.heure_debut;
BEGIN
    SELECT id INTO v_medecin_id
    FROM utilisateurs
    WHERE nom = 'Benali' AND role = 'MEDECIN';

    FOR ligne IN c_rdv LOOP
        DBMS_OUTPUT.PUT_LINE(TO_CHAR(ligne.date_creneau, 'DD-MM-YYYY') || ' '
            || ligne.heure_debut || ' ' || ligne.nom || ' ' || ligne.statut);
    END LOOP;
END;
/
