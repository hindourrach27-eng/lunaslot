const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";
const TOKEN_KEY = "medislot_access_token";
const USER_KEY = "medislot_utilisateur";

export type Role = "PATIENT" | "SECRETAIRE" | "MEDECIN";
export type Statut = "CONFIRME" | "TERMINE" | "ANNULE" | "ABSENT";

export type Utilisateur = {
  id: number;
  nom: string;
  prenom: string;
  role: Role;
  telephone?: string;
  email?: string | null;
};

export type Medecin = {
  id: number;
  nom: string;
  prenom: string;
  specialite: string;
};

export type Creneau = {
  id: number;
  medecin_id: number;
  date: string;
  heure_debut: string;
  heure_fin: string;
  est_reserve: boolean;
  est_bloque: boolean;
  raison_blocage?: string | null;
};

export type RendezVous = {
  id: number;
  medecin_id: number;
  medecin_nom: string;
  medecin_prenom: string;
  specialite: string;
  date: string;
  heure_debut: string;
  heure_fin: string;
  motif: string;
  statut: Statut;
  annulable: boolean;
};

export type PlanningItem = {
  creneau_id: number;
  date: string;
  heure_debut: string;
  heure_fin: string;
  medecin_id: number;
  medecin_nom: string;
  medecin_prenom: string;
  est_reserve: boolean;
  est_bloque: boolean;
  rendez_vous_id: number | null;
  patient_id: number | null;
  patient_nom: string | null;
  patient_prenom: string | null;
  motif: string | null;
  statut: Statut | null;
};

export type Patient = {
  id: number;
  nom: string;
  prenom: string;
  telephone: string;
  email: string | null;
  date_naissance: string;
  adresse: string | null;
};

export type CreneauGrille = Creneau & { raison_blocage?: string | null };

export type PlanningMedecin = {
  id: number;
  date?: string;
  heure: string;
  patient_id: number;
  patient_nom: string;
  patient_prenom: string;
  patient_age: number;
  patient_telephone: string;
  motif: string;
  statut: Statut;
};

export type ProchainRendezVous = {
  id: number;
  date: string;
  heure: string;
  patient_id: number;
  patient_nom: string;
  patient_prenom: string;
  motif: string;
  statut: Statut;
};

export type PatientMedecin = {
  id: number;
  nom: string;
  prenom: string;
  telephone: string;
  age: number;
  nombre_consultations: number;
  derniere_consultation: string | null;
  prochain_rendez_vous: string | null;
  rendez_vous_total: number;
  rendez_vous_confirmes: number;
  rendez_vous_termines: number;
  rendez_vous_absents: number;
  rendez_vous_annules: number;
};

export type PlanningMedecinReponse = {
  rendez_vous: PlanningMedecin[];
  creneaux_ouverts: number;
  creneaux_libres: number;
  a_venir: number;
  termines: number;
  absents: number;
};

export type Consultation = {
  id: number;
  rendez_vous_id: number;
  date: string;
  heure?: string;
  statut?: Statut;
  date_consultation?: string | null;
  date_rendez_vous?: string;
  motif?: string;
  diagnostic: string | null;
  prescription: string | null;
  observations: string | null;
};

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}, expectedStatus = 200): Promise<T> {
  const token = localStorage.getItem(TOKEN_KEY);
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(body?.detail || "Une erreur est survenue.", response.status);
  }
  if (response.status !== expectedStatus) {
    throw new ApiError("La réponse du serveur est inattendue.", response.status);
  }
  return body as T;
}

export const api = {
  async connexion(email: string, motDePasse: string) {
    const result = await request<{ access_token: string; utilisateur: Utilisateur }>("/auth/connexion", {
      method: "POST",
      body: JSON.stringify({ email, mot_de_passe: motDePasse }),
    });
    localStorage.setItem(TOKEN_KEY, result.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(result.utilisateur));
    return result.utilisateur;
  },
  async inscription(data: {
    nom: string;
    prenom: string;
    email: string;
    telephone: string;
    date_naissance: string;
    adresse: string;
    mot_de_passe: string;
  }) {
    return request<Utilisateur>("/auth/inscription", {
      method: "POST",
      body: JSON.stringify(data),
    }, 201);
  },
  async medecins() {
    return request<Medecin[]>("/medecins");
  },
  async creneauxLibres(medecinId: number, debut: string, fin: string) {
    return request<Creneau[]>(`/medecins/${medecinId}/creneaux-libres?debut=${debut}&fin=${fin}`);
  },
  async planning(date: string, vue: "jour" | "semaine", medecinId?: number) {
    const filtre = medecinId ? `&medecin_id=${medecinId}` : "";
    return request<PlanningItem[]>(`/planning?date=${date}&vue=${vue}${filtre}`);
  },
  async grilleCreneaux(medecinId: number, debut: string, fin: string) {
    return request<CreneauGrille[]>(`/creneaux?medecin_id=${medecinId}&debut=${debut}&fin=${fin}`);
  },
  async genererCreneaux(data: {
    medecin_id: number;
    date_debut: string;
    date_fin: string;
    matin: boolean;
    apres_midi: boolean;
  }) {
    return request<{ nombre_crees: number }>("/creneaux/generer", {
      method: "POST",
      body: JSON.stringify(data),
    }, 200);
  },
  async bloquerCreneau(id: number, raison: string) {
    return request<CreneauGrille>(`/creneaux/${id}/bloquer`, {
      method: "PATCH",
      body: JSON.stringify({ raison }),
    });
  },
  async debloquerCreneau(id: number) {
    return request<CreneauGrille>(`/creneaux/${id}/debloquer`, { method: "PATCH" });
  },
  async rechercherPatients(recherche: string) {
    return request<Patient[]>(`/patients?recherche=${encodeURIComponent(recherche)}`);
  },
  async enregistrerPatient(data: {
    nom: string;
    prenom: string;
    telephone: string;
    email?: string;
    date_naissance: string;
    adresse?: string;
  }) {
    return request<Patient>("/patients", {
      method: "POST",
      body: JSON.stringify(data),
    }, 201);
  },
  async prendreRendezVousPourPatient(patientId: number, creneauId: number, motif: string) {
    return request<{ id: number }>("/rendez-vous", {
      method: "POST",
      body: JSON.stringify({ patient_id: patientId, creneau_id: creneauId, motif }),
    }, 201);
  },
  async deplacerRendezVous(id: number, nouveauCreneauId: number) {
    return request(`/rendez-vous/${id}/deplacer`, {
      method: "PATCH",
      body: JSON.stringify({ nouveau_creneau_id: nouveauCreneauId }),
    });
  },
  async marquerAbsent(id: number) {
    return request(`/rendez-vous/${id}/absent`, { method: "PATCH" });
  },
  async planningMedecin(date: string) {
    return request<PlanningMedecinReponse>(`/medecin/planning?date=${date}`);
  },
  async planningMedecinSemaine(date: string) {
    return request<PlanningMedecinReponse>(`/medecin/planning?date=${date}&vue=semaine`);
  },
  async prochainsRendezVous(limite = 5, apres?: string) {
    const date = apres ? `&apres=${apres}` : "";
    return request<ProchainRendezVous[]>(`/medecin/prochains-rendez-vous?limite=${limite}${date}`);
  },
  async patientsMedecin(recherche = "") {
    return request<PatientMedecin[]>(`/medecin/patients?recherche=${encodeURIComponent(recherche)}`);
  },
  async historiquePatient(patientId: number) {
    return request<Consultation[]>(`/patients/${patientId}/historique`);
  },
  async creerConsultation(data: { rendez_vous_id: number; diagnostic: string; prescription?: string; observations?: string }) {
    return request<Consultation>("/consultations", {
      method: "POST",
      body: JSON.stringify(data),
    }, 201);
  },
  async compteRendu(rendezVousId: number) {
    return request<Consultation>(`/consultations/rendez-vous/${rendezVousId}`);
  },
  async prendreRendezVous(creneauId: number, motif: string) {
    return request<{ id: number }>("/rendez-vous", {
      method: "POST",
      body: JSON.stringify({ creneau_id: creneauId, motif }),
    }, 201);
  },
  async mesRendezVous() {
    return request<RendezVous[]>("/rendez-vous/mes-rendez-vous");
  },
  async annulerRendezVous(id: number) {
    return request<RendezVous>(`/rendez-vous/${id}/annuler`, { method: "PATCH" });
  },
  deconnexion() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  },
  utilisateur(): Utilisateur | null {
    const value = localStorage.getItem(USER_KEY);
    return value ? (JSON.parse(value) as Utilisateur) : null;
  },
  estConnecte() {
    return Boolean(localStorage.getItem(TOKEN_KEY));
  },
};
