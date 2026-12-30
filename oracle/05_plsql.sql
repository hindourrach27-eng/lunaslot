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

-- Bloc 2 : pourcentage de rendez-vous par statut
DECLARE
    v_total NUMBER;
    CURSOR c_statut IS
        SELECT statut, COUNT(*) AS nombre
        FROM rendez_vous
        GROUP BY statut
        ORDER BY statut;
BEGIN
    SELECT COUNT(*) INTO v_total FROM rendez_vous;

    IF v_total = 0 THEN
        DBMS_OUTPUT.PUT_LINE('Aucun rendez-vous.');
    ELSE
        FOR ligne IN c_statut LOOP
            DBMS_OUTPUT.PUT_LINE(ligne.statut || ' : '
                || ROUND(ligne.nombre * 100 / v_total, 1) || ' %');
        END LOOP;
    END IF;
END;
/
