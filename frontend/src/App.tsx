import { useEffect, useState, type ReactNode } from "react";
import { api, type Creneau, type CreneauGrille, type Medecin, type Patient, type PlanningItem, type RendezVous, type Statut, type Utilisateur, ApiError } from "./api";
import { SelecteurCreneau } from "./components/SelecteurCreneau";
import { IndicateurProgression } from "./components/IndicateurProgression";

type Screen = "login" | "register" | "home" | "booking" | "appointments" | "secPlanning" | "secBooking" | "secSlots" | "doctorPlanning" | "doctorPatients" | "doctorHistory" | "doctorConsultation" | "doctorReport";
type Navigate = (screen: Screen, date?: string) => void;
type IconName = "home" | "calendar" | "list" | "logout" | "clock" | "user" | "heart" | "chevron" | "check" | "close";

function Icon({ name, size = 20 }: { name: IconName; size?: number }) {
  const paths: Record<IconName, ReactNode> = {
    home: <><path d="M3 11.5 12 4l9 7.5" /><path d="M5.5 10.5V20h13v-9.5M9.5 20v-6h5v6" /></>,
    calendar: <><rect x="3" y="5" width="18" height="16" rx="2" /><path d="M8 3v4M16 3v4M3 10h18" /></>,
    list: <><path d="M9 6h11M9 12h11M9 18h11" /><path d="M4 6h.01M4 12h.01M4 18h.01" /></>,
    logout: <><path d="M10 5H5v14h5M14 8l4 4-4 4M9 12h9" /></>,
    clock: <><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></>,
    user: <><circle cx="12" cy="8" r="4" /><path d="M4.5 21a7.5 7.5 0 0 1 15 0" /></>,
    heart: <><path d="M20.8 5.7a5.4 5.4 0 0 0-7.6 0L12 6.9l-1.2-1.2a5.4 5.4 0 0 0-7.6 7.6L12 22l8.8-8.7a5.4 5.4 0 0 0 0-7.6Z" /></>,
    chevron: <path d="m9 18 6-6-6-6" />,
    check: <path d="m5 12 4 4L19 6" />,
    close: <path d="m6 6 12 12M18 6 6 18" />,
  };
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">{paths[name]}</svg>;
}

function Logo({ light = false }: { light?: boolean }) {
  return <div className={`logo ${light ? "logo-light" : ""}`}><span className="logo-mark"><img src="/logo_claire.svg" alt="" /></span><span>LunaSlot</span></div>;
}

function Button({ children, onClick, variant = "primary", type = "button", disabled = false, className = "" }: {
  children: ReactNode; onClick?: () => void; variant?: "primary" | "secondary" | "danger" | "ghost"; type?: "button" | "submit"; disabled?: boolean; className?: string;
}) {
  return <button type={type} className={`btn btn-${variant} ${className}`} onClick={onClick} disabled={disabled}>{children}</button>;
}

function Field({ label, type = "text", placeholder, required = false, value, onChange }: {
  label: string; type?: string; placeholder?: string; required?: boolean; value?: string; onChange?: (value: string) => void;
}) {
  return <label className="field"><span>{label}</span><input type={type} placeholder={placeholder} required={required} value={value} onChange={(event) => onChange?.(event.target.value)} /></label>;
}

function AuthLayout({ children, quote }: { children: ReactNode; quote: string }) {
  return <main className="auth-page"><section className="auth-brand"><Logo light /><div className="brand-message"><span className="brand-eyebrow">Votre santé, simplement</span><p>{quote}</p><div className="trust-row"><span><Icon name="check" size={16} /></span>Prise de rendez-vous rapide et sécurisée</div></div><div className="brand-orbit orbit-one" /><div className="brand-orbit orbit-two" /></section><section className="auth-form-wrap">{children}<p className="copyright">© 2026 LunaSlot · Vos données sont protégées</p></section></main>;
}

const demos = {
  patient: { email: "karim.alaoui@medislot.ma", password: "Demo1234!" },
  secretary: { email: "nadia.berrada@medislot.ma", password: "Demo1234!" },
  doctor: { email: "amina.benali@medislot.ma", password: "Demo1234!" },
};

function Login({ navigate }: { navigate: (screen: Screen) => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const user = await api.connexion(email, password);
      navigate(user.role === "PATIENT" ? "home" : user.role === "SECRETAIRE" ? "secPlanning" : "home");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Connexion impossible.");
    } finally {
      setLoading(false);
    }
  };
  const demo = (name: keyof typeof demos) => {
    setEmail(demos[name].email);
    setPassword(demos[name].password);
  };
  return <AuthLayout quote="Prenez soin de vous. Nous nous occupons du reste."><form className="auth-card" onSubmit={submit}><div className="mobile-logo"><Logo /></div><span className="kicker">Connexion</span><h1>Heureux de vous revoir</h1><p className="intro">Connectez-vous pour accéder à vos rendez-vous.</p>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}<div className="form-stack"><Field label="Adresse e-mail" type="email" placeholder="karim.alaoui@email.com" required value={email} onChange={setEmail} /><Field label="Mot de passe" type="password" placeholder="••••••••" required value={password} onChange={setPassword} /></div><Button type="submit" disabled={loading} className="btn-full login-submit">{loading ? "Connexion..." : "Se connecter"} <Icon name="chevron" size={18} /></Button><div className="demo-access"><span>Accès démo :</span><button type="button" onClick={() => demo("patient")}>Patient</button><button type="button" onClick={() => demo("secretary")}>Secrétaire</button><button type="button" onClick={() => demo("doctor")}>Médecin</button></div><p className="auth-switch">Vous n’avez pas encore de compte ? <button type="button" onClick={() => navigate("register")}>Créer un compte</button></p></form></AuthLayout>;
}

function Register({ navigate, onAuthenticated }: { navigate: (screen: Screen) => void; onAuthenticated: (user: Utilisateur) => void }) {
  const [values, setValues] = useState({ nom: "", prenom: "", email: "", telephone: "", date_naissance: "", adresse: "", mot_de_passe: "", confirmation: "" });
  const [error, setError] = useState("");
  const update = (key: keyof typeof values) => (value: string) => setValues((current) => ({ ...current, [key]: value }));
  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setError("");
    if (values.mot_de_passe !== values.confirmation) {
      setError("Les mots de passe ne correspondent pas.");
      return;
    }
    if (values.mot_de_passe.length < 8) {
      setError("Le mot de passe doit contenir au moins 8 caractères.");
      return;
    }
    try {
      await api.inscription({
        nom: values.nom,
        prenom: values.prenom,
        email: values.email,
        telephone: values.telephone,
        date_naissance: values.date_naissance,
        adresse: values.adresse,
        mot_de_passe: values.mot_de_passe,
      });
      const user = await api.connexion(values.email, values.mot_de_passe);
      onAuthenticated(user);
      navigate("home");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Inscription impossible.");
    }
  };
  return <AuthLayout quote="Un compte unique pour gérer simplement tous vos rendez-vous."><form className="auth-card register-card" onSubmit={submit}><button className="back-link" type="button" onClick={() => navigate("login")}>‹ Retour à la connexion</button><span className="kicker">Nouveau patient</span><h1>Créer mon compte</h1><p className="intro">Renseignez vos informations personnelles.</p>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}<div className="form-grid"><Field label="Nom" placeholder="Alaoui" required value={values.nom} onChange={update("nom")} /><Field label="Prénom" placeholder="Karim" required value={values.prenom} onChange={update("prenom")} /><Field label="Adresse e-mail" type="email" placeholder="karim@email.com" required value={values.email} onChange={update("email")} /><Field label="Téléphone" type="tel" placeholder="06 12 34 56 78" required value={values.telephone} onChange={update("telephone")} /><Field label="Date de naissance" type="date" required value={values.date_naissance} onChange={update("date_naissance")} /><Field label="Adresse" placeholder="12 rue des Lilas" required value={values.adresse} onChange={update("adresse")} /><Field label="Mot de passe" type="password" placeholder="8 caractères minimum" required value={values.mot_de_passe} onChange={update("mot_de_passe")} /><Field label="Confirmation" type="password" placeholder="Confirmez le mot de passe" required value={values.confirmation} onChange={update("confirmation")} /></div><Button type="submit" className="btn-full">Créer mon compte <Icon name="chevron" size={18} /></Button><p className="auth-switch">Vous avez déjà un compte ? <button type="button" onClick={() => navigate("login")}>Se connecter</button></p></form></AuthLayout>;
}

function Sidebar({ screen, navigate, user }: { screen: Screen; navigate: (screen: Screen) => void; user: Utilisateur }) {
  const logout = () => { api.deconnexion(); navigate("login"); };
  const secretary = user.role === "SECRETAIRE";
  const doctor = user.role === "MEDECIN";
  return <aside className="sidebar"><Logo light /><nav>{secretary ? <><button className={screen === "secPlanning" ? "active" : ""} onClick={() => navigate("secPlanning")}><Icon name="calendar" />Planning du cabinet</button><button className={screen === "secSlots" ? "active" : ""} onClick={() => navigate("secSlots")}><Icon name="clock" />Gestion des créneaux</button><button className={screen === "secBooking" ? "active" : ""} onClick={() => navigate("secBooking")}><Icon name="user" />Nouveau rendez-vous</button></> : doctor ? <><button className={screen === "doctorPlanning" ? "active" : ""} onClick={() => navigate("doctorPlanning")}><Icon name="calendar" />Mon planning</button><button className={screen === "doctorPatients" || screen === "doctorHistory" ? "active" : ""} onClick={() => navigate("doctorPatients")}><Icon name="user" />Mes patients</button></> : <><button className={screen === "home" ? "active" : ""} onClick={() => navigate("home")}><Icon name="home" />Accueil</button><button className={screen === "booking" ? "active" : ""} onClick={() => navigate("booking")}><Icon name="calendar" />Prendre un rendez-vous</button><button className={screen === "appointments" ? "active" : ""} onClick={() => navigate("appointments")}><Icon name="list" />Mes rendez-vous</button></>}</nav><div className="sidebar-bottom"><div className="mini-profile"><span>{user.prenom[0]}{user.nom[0]}</span><div><strong>{user.prenom} {user.nom}</strong><small>{secretary ? "Secrétaire" : doctor ? "Médecin" : "Patient"}</small></div></div><button onClick={logout}><Icon name="logout" />Déconnexion</button></div></aside>;
}

function AppShell({ screen, navigate, user, children }: { screen: Screen; navigate: (screen: Screen) => void; user: Utilisateur; children: ReactNode }) {
  return <div className="app-shell"><Sidebar screen={screen} navigate={navigate} user={user} /><main className="main-content"><header className="topbar"><div /><div className="profile"><span className="avatar">{user.prenom[0]}{user.nom[0]}</span><div><strong>{user.prenom} {user.nom}</strong><small>{user.role === "SECRETAIRE" ? "Secrétaire" : user.role === "MEDECIN" ? "Médecin" : "Patient"}</small></div><span>⌄</span></div></header>{children}</main></div>;
}

function Status({ value }: { value: Statut }) {
  const labels: Record<Statut, string> = { CONFIRME: "Confirmé", TERMINE: "Terminé", ANNULE: "Annulé", ABSENT: "Absent" };
  return <span className={`status status-${labels[value].toLowerCase().replace("é", "e")}`}><i />{labels[value]}</span>;
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "2-digit", month: "long", year: "numeric" }).format(new Date(`${value}T12:00:00`));
}

function Home({ navigate, user }: { navigate: (screen: Screen) => void; user: Utilisateur }) {
  const [appointments, setAppointments] = useState<RendezVous[]>([]);
  useEffect(() => { api.mesRendezVous().then(setAppointments).catch(() => undefined); }, []);
  const next = appointments.find((item) => item.statut === "CONFIRME");
  return <div className="page home-page"><div className="page-heading"><span className="kicker">{formatDate(new Date().toISOString().slice(0, 10))}</span><h1>Bonjour {user.prenom}</h1><p>Voici un aperçu de votre espace santé.</p></div><section className="next-card"><div className="next-main"><div className="section-label"><span><Icon name="calendar" size={18} /></span>Mon prochain rendez-vous</div>{next ? <><div className="appointment-doctor"><div className="doctor-initials">{next.medecin_prenom[0]}{next.medecin_nom[0]}</div><div><h2>Dr. {next.medecin_prenom} {next.medecin_nom}</h2><p>{next.specialite}</p></div></div><div className="appointment-meta"><div><span className="meta-icon"><Icon name="calendar" /></span><div><small>Date</small><strong>{formatDate(next.date)}</strong></div></div><div><span className="meta-icon"><Icon name="clock" /></span><div><small>Heure</small><strong>{next.heure_debut.slice(0, 5)}</strong></div></div><Status value={next.statut} /></div></> : <div className="empty-state"><h2>Aucun rendez-vous à venir</h2><p>Choisissez un créneau quand vous le souhaitez.</p></div>}</div><div className="next-side"><div className="decor-cross">+</div><Icon name="heart" size={48} /><p>Vous pouvez annuler un rendez-vous jusqu’à 24 h avant.</p></div></section><div className="home-grid"><section className="action-card"><div className="action-icon"><Icon name="calendar" size={28} /></div><div><h2>Besoin de consulter ?</h2><p>Choisissez votre médecin et trouvez un créneau en quelques clics.</p></div><Button onClick={() => navigate("booking")}>Prendre un rendez-vous <Icon name="chevron" size={18} /></Button></section><section className="summary-card"><div className="summary-top"><span className="meta-icon"><Icon name="list" /></span><div><small>Rendez-vous cette année</small><strong>{appointments.length.toString().padStart(2, "0")}</strong></div></div><button onClick={() => navigate("appointments")}>Voir mon historique <Icon name="chevron" size={17} /></button></section></div></div>;
}

function Booking({ navigate }: { navigate: (screen: Screen) => void }) {
  const [step, setStep] = useState(1);
  const [doctors, setDoctors] = useState<Medecin[]>([]);
  const [doctorId, setDoctorId] = useState<number>();
  const [selected, setSelected] = useState<Creneau>();
  const [motif, setMotif] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  useEffect(() => { api.medecins().then((items) => { setDoctors(items); setDoctorId(items[0]?.id); }).catch((err) => setError(err.message)); }, []);
  const [reloadSlots, setReloadSlots] = useState(0);
  const selectedDoctor = doctors.find((doctor) => doctor.id === doctorId);
  const submit = async () => {
    if (!selected) return;
    try {
      await api.prendreRendezVous(selected.id, motif);
      setSuccess(true);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Réservation impossible.");
      setReloadSlots((current) => current + 1);
      setSelected(undefined);
      setStep(2);
    }
  };
  return <div className="page booking-page"><div className="page-heading booking-heading"><button className="back-circle" onClick={() => step > 1 ? setStep(step - 1) : navigate("home")}>‹</button><div><span className="kicker">Nouveau rendez-vous</span><h1>Prendre un rendez-vous</h1><p>Choisissez le professionnel et le créneau qui vous conviennent.</p></div></div><IndicateurProgression etapes={["Choix du médecin", "Date et heure", "Confirmation"]} etapeActuelle={step} />{error && <div className="error-alert"><span>!</span><strong>{error}</strong><button onClick={() => setError("")}><Icon name="close" size={18} /></button></div>}{step === 1 && <section className="booking-panel"><div className="panel-heading"><div><h2>Choisissez votre médecin</h2><p>{doctors.length} praticiens sont disponibles dans votre cabinet.</p></div></div><div className="doctor-grid">{doctors.map((doctor) => <button className={`doctor-card ${doctor.id === doctorId ? "selected" : ""}`} key={doctor.id} onClick={() => setDoctorId(doctor.id)}><span className="selection-check"><Icon name="check" size={15} /></span><span className="doctor-initials large">{doctor.prenom[0]}{doctor.nom[0]}</span><strong>Dr. {doctor.prenom} {doctor.nom}</strong><span>{doctor.specialite}</span><small>Disponibilités réelles sur le mois affiché</small></button>)}</div><div className="panel-actions"><span /><Button disabled={!doctorId} onClick={() => setStep(2)}>Continuer <Icon name="chevron" size={18} /></Button></div></section>}{step === 2 && <section className="booking-panel"><div className="panel-heading"><div><h2>Choisissez un créneau</h2><p>Disponibilités de Dr. {selectedDoctor?.prenom} {selectedDoctor?.nom} · créneaux de 30 minutes</p></div></div><SelecteurCreneau medecinId={doctorId} value={selected} onChange={(slot) => { setSelected(slot); setError(""); }} reloadKey={reloadSlots} /><div className="panel-actions"><Button variant="ghost" onClick={() => setStep(1)}>Retour</Button><Button disabled={!selected} onClick={() => setStep(3)}>Continuer <Icon name="chevron" size={18} /></Button></div></section>}{step === 3 && <section className="booking-panel confirmation-panel">{success ? <div className="success-state"><span><Icon name="check" size={32} /></span><h2>Votre rendez-vous est confirmé</h2><p>Retrouvez-le à tout moment dans Mes rendez-vous.</p><Button onClick={() => navigate("appointments")}>Voir mes rendez-vous</Button></div> : <><div className="panel-heading"><div><h2>Confirmez votre rendez-vous</h2><p>Vérifiez les informations avant de confirmer.</p></div></div><div className="recap-card"><span className="doctor-initials">{selectedDoctor?.prenom[0]}{selectedDoctor?.nom[0]}</span><div className="recap-doctor"><small>Médecin</small><strong>Dr. {selectedDoctor?.prenom} {selectedDoctor?.nom}</strong><span>{selectedDoctor?.specialite}</span></div><div className="recap-separator" /><div><small>Date</small><strong>{selected && formatDate(selected.date)}</strong></div><div><small>Heure</small><strong>{selected?.heure_debut.slice(0, 5)}</strong></div></div><label className="field reason-field"><span>Motif de la consultation</span><textarea value={motif} onChange={(event) => setMotif(event.target.value)} placeholder="Décrivez brièvement le motif de votre consultation..." /><small>Ces informations seront transmises au médecin.</small></label><div className="panel-actions"><Button variant="ghost" onClick={() => setStep(2)}>Retour</Button><Button disabled={!motif.trim()} onClick={submit}>Confirmer le rendez-vous <Icon name="check" size={18} /></Button></div></>}</section>}</div>;
}

function Appointments({ navigate }: { navigate: (screen: Screen) => void }) {
  const [appointments, setAppointments] = useState<RendezVous[]>([]);
  const [selected, setSelected] = useState<RendezVous>();
  const [tab, setTab] = useState<"tous" | "a-venir" | "passes">("tous");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const load = () => api.mesRendezVous().then(setAppointments).catch((err) => setError(err.message));
  useEffect(() => {
    load();
  }, []);
  const cancel = async () => {
    if (!selected) return;
    try { await api.annulerRendezVous(selected.id); setSelected(undefined); setSuccess("Votre rendez-vous a bien été annulé."); load(); }
    catch (err) { setError(err instanceof ApiError ? err.message : "Annulation impossible."); }
  };
  const filteredAppointments = appointments.filter((item) => tab === "tous" || (tab === "a-venir" ? item.statut === "CONFIRME" : item.statut !== "CONFIRME"));
  return <div className="page appointments-page"><div className="page-heading page-heading-row"><div><span className="kicker">Votre suivi</span><h1>Mes rendez-vous</h1><p>Consultez et gérez l’ensemble de vos rendez-vous.</p></div><Button onClick={() => navigate("booking")}>+ Nouveau rendez-vous</Button></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}{success && <div className="success-banner"><Icon name="check" size={18} />{success}</div>}<div className="tabs"><button className={tab === "tous" ? "active" : ""} onClick={() => setTab("tous")}>Tous <span>{appointments.length}</span></button><button className={tab === "a-venir" ? "active" : ""} onClick={() => setTab("a-venir")}>À venir <span>{appointments.filter((item) => item.statut === "CONFIRME").length}</span></button><button className={tab === "passes" ? "active" : ""} onClick={() => setTab("passes")}>Passés <span>{appointments.filter((item) => item.statut !== "CONFIRME").length}</span></button></div><section className="table-card"><table><thead><tr><th>Date</th><th>Heure</th><th>Médecin</th><th>Spécialité</th><th>Motif</th><th>Statut</th><th>Actions</th></tr></thead><tbody>{filteredAppointments.map((item) => <tr key={item.id}><td><strong>{formatDate(item.date)}</strong></td><td>{item.heure_debut.slice(0, 5)}</td><td><strong>Dr. {item.medecin_prenom} {item.medecin_nom}</strong></td><td>{item.specialite}</td><td>{item.motif}</td><td><Status value={item.statut} /></td><td>{item.statut === "CONFIRME" && (item.annulable ? <Button variant="danger" onClick={() => setSelected(item)}>Annuler</Button> : <span className="no-cancel" title="Annulation impossible moins de 24 h avant.">Non annulable <span>i</span></span>)}</td></tr>)}</tbody></table><div className="table-footer">{filteredAppointments.length} rendez-vous affiché(s)</div></section><div className="info-note"><span>i</span><p><strong>Politique d’annulation</strong>Les rendez-vous peuvent être annulés jusqu’à 24 heures avant l’heure prévue. Passé ce délai, veuillez appeler le cabinet.</p></div>{selected && <div className="modal-overlay"><div className="modal"><button className="modal-close" onClick={() => setSelected(undefined)}><Icon name="close" /></button><span className="modal-icon"><Icon name="calendar" size={26} /></span><h2>Annuler ce rendez-vous ?</h2><p>Cette action est définitive. Le créneau sera de nouveau proposé aux autres patients.</p><div className="modal-recap"><strong>Dr. {selected.medecin_prenom} {selected.medecin_nom}</strong><span>{formatDate(selected.date)} · {selected.heure_debut.slice(0, 5)}</span></div><div className="modal-actions"><Button variant="secondary" onClick={() => setSelected(undefined)}>Garder le rendez-vous</Button><Button variant="danger" onClick={cancel}>Confirmer l’annulation</Button></div></div></div>}</div>;
}

function dateIso(value: Date) {
  return value.toISOString().slice(0, 10);
}

function addDays(value: string, amount: number) {
  const date = new Date(`${value}T12:00:00`);
  date.setDate(date.getDate() + amount);
  return dateIso(date);
}

function estWeekend(value: string) {
  const jour = new Date(`${value}T12:00:00`).getDay();
  return jour === 0 || jour === 6;
}

function SecretaryPlanning({ navigate, initialDate }: { navigate: Navigate; initialDate?: string }) {
  const [date, setDate] = useState(initialDate || dateIso(new Date()));
  const [view, setView] = useState<"jour" | "semaine">("jour");
  const [doctors, setDoctors] = useState<Medecin[]>([]);
  const [doctorId, setDoctorId] = useState<number>();
  const [items, setItems] = useState<PlanningItem[]>([]);
  const [selected, setSelected] = useState<PlanningItem>();
  const [moveOpen, setMoveOpen] = useState(false);
  const [moveReloadKey, setMoveReloadKey] = useState(0);
  const [moveSlot, setMoveSlot] = useState<Creneau>();
  const [moveError, setMoveError] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const load = async () => {
    try { setItems(await api.planning(date, view, doctorId)); setError(""); }
    catch (err) { setError(err instanceof ApiError ? err.message : "Chargement du planning impossible."); }
  };
  useEffect(() => { api.medecins().then(setDoctors).catch((err) => setError(err.message)); }, []);
  useEffect(() => { load(); }, [date, view, doctorId]);
  const moveDate = (amount: number) => setDate(addDays(date, view === "semaine" ? amount * 7 : amount));
  const openMove = (item: PlanningItem) => {
    setSelected(item);
    setMoveSlot(undefined);
    setMoveError("");
    setMoveOpen(true);
    setMoveReloadKey((current) => current + 1);
    setError("");
  };
  const action = async (operation: () => Promise<unknown>, message: string) => {
    try { await operation(); setSuccess(message); setSelected(undefined); setMoveOpen(false); await load(); }
    catch (err) {
      const message = err instanceof ApiError ? err.message : "Action impossible.";
      setError(message);
      if (err instanceof ApiError && err.status === 409) {
        setMoveError(message);
        setMoveReloadKey((current) => current + 1);
      }
    }
  };
  const visible = items.filter((item) => view === "jour" || item.date >= date && item.date <= addDays(date, 6));
  const rows = [...new Set(visible.map((item) => `${item.date}|${item.heure_debut}`))].sort();
  const creneauxOuverts = visible.filter((item) => !item.est_bloque).length;
  const creneauxLibres = visible.filter((item) => !item.est_bloque && !item.est_reserve).length;
  const rendezVousVisibles = visible.filter((item) => item.rendez_vous_id).length;
  const prochainJourOuvre = () => {
    let prochain = new Date(`${date}T12:00:00`);
    do prochain.setDate(prochain.getDate() + 1);
    while (prochain.getDay() === 0 || prochain.getDay() === 6);
    setDate(dateIso(prochain));
  };
  const message = estWeekend(date)
    ? <><h2>Le cabinet est fermé ce jour-là</h2><p>Aucun créneau n'est ouvert le week-end.</p><Button onClick={prochainJourOuvre}>Aller au prochain jour ouvré</Button></>
    : creneauxOuverts === 0
      ? <><h2>Aucun créneau n'est ouvert ce jour-là</h2><p>Le planning ne contient aucun créneau ouvert pour cette date.</p></>
      : null;
  const note = view === "jour" && !message && rendezVousVisibles === 0
    ? `Aucun rendez-vous ce jour-là · ${creneauxLibres} créneau${creneauxLibres > 1 ? "x" : ""} libre${creneauxLibres > 1 ? "s" : ""}`
    : null;
  return <div className="page secretary-page"><div className="page-heading page-heading-row"><div><span className="kicker">Organisation du cabinet</span><h1>Planning du cabinet</h1><p>Consultez et gérez les rendez-vous de tous les médecins.</p></div><Button onClick={() => navigate("secBooking")}>+ Nouveau rendez-vous</Button></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}{success && <div className="success-banner"><Icon name="check" size={18} />{success}</div>}<div className="planning-toolbar"><div className="date-nav"><button onClick={() => moveDate(-1)}>‹</button><strong>{view === "jour" ? formatDate(date) : `Semaine du ${formatDate(date)}`}</strong><button onClick={() => moveDate(1)}>›</button><Button variant="secondary" onClick={() => setDate(dateIso(new Date()))}>Aujourd’hui</Button></div><div className="toolbar-right"><select aria-label="Filtrer par médecin" value={doctorId ?? ""} onChange={(event) => setDoctorId(event.target.value ? Number(event.target.value) : undefined)}><option value="">Tous les médecins</option>{doctors.map((doctor) => <option key={doctor.id} value={doctor.id}>Dr. {doctor.prenom} {doctor.nom}</option>)}</select><div className="view-toggle"><button className={view === "jour" ? "active" : ""} onClick={() => setView("jour")}>Jour</button><button className={view === "semaine" ? "active" : ""} onClick={() => setView("semaine")}>Semaine</button></div></div></div>{view === "jour" && message ? <section className="empty-state secretary-closed"><Icon name="calendar" size={34} />{message}</section> : <>{note && <p className="planning-note">{note}</p>}<section className="planning-board"><div className="planning-head"><div>Heure</div>{(doctorId ? doctors.filter((doctor) => doctor.id === doctorId) : doctors).map((doctor) => <div key={doctor.id}><span><strong>Dr. {doctor.prenom} {doctor.nom}</strong><small>{doctor.specialite}</small></span></div>)}</div>{rows.map((key) => { const [day, time] = key.split("|"); return <div className="planning-row" key={key}><div className="time-cell">{view === "semaine" && <small>{formatDate(day).split(" ")[0]} </small>}{time.slice(0, 5)}</div>{(doctorId ? doctors.filter((doctor) => doctor.id === doctorId) : doctors).map((doctor) => { const item = visible.find((entry) => entry.date === day && entry.heure_debut === time && entry.medecin_id === doctor.id); return item?.rendez_vous_id ? <button className="planning-appt" key={doctor.id} onClick={() => setSelected(item)}><strong>{item.patient_prenom} {item.patient_nom}</strong><small>{item.motif}</small><Status value={item.statut!} /></button> : <div className={`planning-free ${item?.est_bloque ? "blocked" : ""}`} key={doctor.id}>{item?.est_bloque ? "Bloqué" : "Libre"}</div>; })}</div>; })}</section></>}{selected && <div className="detail-drawer"><div className="drawer-head"><div><span className="kicker">Détails du rendez-vous</span><h2>{selected.patient_prenom} {selected.patient_nom}</h2></div><button onClick={() => { setSelected(undefined); setMoveOpen(false); }}><Icon name="close" /></button></div><div className="detail-list"><div><small>Médecin</small><strong>Dr. {selected.medecin_prenom} {selected.medecin_nom}</strong></div><div><small>Date et heure</small><strong>{formatDate(selected.date)} · {selected.heure_debut.slice(0, 5)}</strong></div><div><small>Motif</small><strong>{selected.motif}</strong></div><div><small>Statut</small><Status value={selected.statut!} /></div></div>{selected.statut === "CONFIRME" && <div className="drawer-actions"><Button onClick={() => openMove(selected)}>Déplacer</Button><Button variant="danger" onClick={() => action(() => api.annulerRendezVous(selected.rendez_vous_id!), "Le rendez-vous a bien été annulé.")}>Annuler</Button><Button variant="secondary" onClick={() => action(() => api.marquerAbsent(selected.rendez_vous_id!), "Le patient a été marqué absent.")}>Marquer absent</Button></div>}</div>}{moveOpen && selected && <div className="modal-overlay"><div className="modal move-modal"><button className="modal-close" onClick={() => setMoveOpen(false)}><Icon name="close" /></button><div className="move-modal-heading"><span className="modal-icon"><Icon name="calendar" size={26} /></span><div><span className="kicker">Déplacement du rendez-vous</span><h2>{selected.patient_prenom} {selected.patient_nom}</h2><p>Dr. {selected.medecin_prenom} {selected.medecin_nom} · {formatDate(selected.date)} à {selected.heure_debut.slice(0, 5)}</p></div></div>{moveError && <div className="error-alert"><span>!</span><strong>{moveError}</strong></div>}<SelecteurCreneau medecinId={selected.medecin_id} moisInitial={selected.date.slice(0, 7)} reloadKey={moveReloadKey} autoSelect={false} onChange={setMoveSlot} /><div className="modal-actions move-modal-actions"><Button variant="secondary" onClick={() => setMoveOpen(false)}>Annuler</Button><Button disabled={!moveSlot} onClick={() => { if (moveSlot) void action(() => api.deplacerRendezVous(selected.rendez_vous_id!, moveSlot.id), "Le rendez-vous a bien été déplacé."); }}>Confirmer le déplacement</Button></div></div></div>}</div>;
}

function SecretarySlots() {
  const [doctors, setDoctors] = useState<Medecin[]>([]);
  const [doctorId, setDoctorId] = useState<number>();
  const [week, setWeek] = useState(() => { const value = new Date(); value.setDate(value.getDate() - value.getDay() + 1); return dateIso(value); });
  const [slots, setSlots] = useState<CreneauGrille[]>([]);
  const [selected, setSelected] = useState<CreneauGrille>();
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [generate, setGenerate] = useState(false);
  const [form, setForm] = useState({ date_debut: week, date_fin: addDays(week, 4), matin: true, apres_midi: true });
  const load = async () => { if (doctorId) try { setSlots(await api.grilleCreneaux(doctorId, week, addDays(week, 6))); setError(""); } catch (err) { setError(err instanceof ApiError ? err.message : "Chargement impossible."); } };
  useEffect(() => { api.medecins().then((items) => { setDoctors(items); setDoctorId(items[0]?.id); }).catch((err) => setError(err.message)); }, []);
  useEffect(() => { load(); }, [doctorId, week]);
  const act = async (operation: () => Promise<unknown>, message: string) => { try { await operation(); setSuccess(message); setSelected(undefined); setReason(""); await load(); } catch (err) { setError(err instanceof ApiError ? err.message : "Action impossible."); } };
  const days = Array.from({ length: 5 }, (_, index) => addDays(week, index));
  return <div className="page secretary-page"><div className="page-heading"><span className="kicker">Organisation du cabinet</span><h1>Gestion des créneaux</h1><p>Ouvrez, bloquez ou débloquez les créneaux de vos médecins.</p></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}{success && <div className="success-banner"><Icon name="check" size={18} />{success}</div>}<div className="slot-toolbar"><div className="date-nav"><button onClick={() => setWeek(addDays(week, -7))}>‹</button><strong>Semaine du {formatDate(week)}</strong><button onClick={() => setWeek(addDays(week, 7))}>›</button></div><div className="toolbar-right"><select aria-label="Choisir un médecin" value={doctorId ?? ""} onChange={(event) => setDoctorId(Number(event.target.value))}>{doctors.map((doctor) => <option key={doctor.id} value={doctor.id}>Dr. {doctor.prenom} {doctor.nom}</option>)}</select><Button onClick={() => setGenerate(true)}>Ouvrir des créneaux</Button></div></div><div className="slot-manage-grid">{days.map((day) => <div className="manage-day" key={day}><header><strong>{formatDate(day).split(" ")[0]}</strong><small>{day}</small></header>{slots.filter((slot) => slot.date === day).map((slot) => <button className={`manage-slot ${slot.est_reserve ? "booked" : ""} ${slot.est_bloque ? "blocked" : ""}`} key={slot.id} onClick={() => setSelected(slot)}><span>{slot.heure_debut.slice(0, 5)} – {slot.heure_fin.slice(0, 5)}</span><strong>{slot.est_reserve ? "Réservé" : slot.est_bloque ? "Bloqué" : "Libre"}</strong>{slot.patient_prenom && <small>{slot.patient_prenom} {slot.patient_nom}</small>}{slot.raison_blocage && <small>{slot.raison_blocage}</small>}</button>)}</div>)}</div>{selected && !selected.est_reserve && <div className="slot-action-card"><div><strong>{selected.est_bloque ? "Débloquer ce créneau" : "Bloquer ce créneau"}</strong><p>{selected.date} · {selected.heure_debut.slice(0, 5)}</p></div>{!selected.est_bloque && <input aria-label="Raison du blocage" placeholder="Raison du blocage" value={reason} onChange={(event) => setReason(event.target.value)} />}{selected.est_bloque ? <Button onClick={() => act(() => api.debloquerCreneau(selected.id), "Le créneau a été débloqué.")}>Débloquer</Button> : <Button disabled={!reason.trim()} onClick={() => act(() => api.bloquerCreneau(selected.id, reason), "Le créneau a été bloqué.")}>Bloquer</Button>}<button className="plain-close" onClick={() => setSelected(undefined)}><Icon name="close" /></button></div>}{generate && <div className="modal-overlay"><div className="modal open-slots-modal"><button className="modal-close" onClick={() => setGenerate(false)}><Icon name="close" /></button><h2>Ouvrir des créneaux</h2><p>Les créneaux sont toujours générés par tranches de 30 minutes conformément à RG1.</p><div className="form-stack"><Field label="Date de début" type="date" value={form.date_debut} onChange={(value) => setForm({ ...form, date_debut: value })} /><Field label="Date de fin" type="date" value={form.date_fin} onChange={(value) => setForm({ ...form, date_fin: value })} /><label className="field"><span>Durée</span><input value="30 minutes 🔒" disabled /></label><label className="check-row"><input type="checkbox" checked={form.matin} onChange={(event) => setForm({ ...form, matin: event.target.checked })} />Matin (09:00 – 12:00)</label><label className="check-row"><input type="checkbox" checked={form.apres_midi} onChange={(event) => setForm({ ...form, apres_midi: event.target.checked })} />Après-midi (14:00 – 18:00)</label></div><Button onClick={() => act(async () => { const result = await api.genererCreneaux({ medecin_id: doctorId!, ...form }); setGenerate(false); return result; }, "Les créneaux ont bien été générés.")}>Générer les créneaux</Button></div></div>}</div>;
}

function SecretaryBooking({ navigate }: { navigate: (screen: Screen) => void }) {
  const [step, setStep] = useState(1);
  const [patients, setPatients] = useState<Patient[]>([]);
  const [patient, setPatient] = useState<Patient>();
  const [search, setSearch] = useState("");
  const [newPatient, setNewPatient] = useState(false);
  const [patientForm, setPatientForm] = useState({ nom: "", prenom: "", telephone: "", email: "", date_naissance: "", adresse: "" });
  const [doctors, setDoctors] = useState<Medecin[]>([]);
  const [doctorId, setDoctorId] = useState<number>();
  const [specialite, setSpecialite] = useState("");
  const [selected, setSelected] = useState<Creneau>();
  const [motif, setMotif] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);
  const [reloadSlots, setReloadSlots] = useState(0);
  useEffect(() => {
    api.rechercherPatients("").then(setPatients).catch((err) => setError(err.message));
    api.medecins().then((items) => { setDoctors(items); setDoctorId(items[0]?.id); }).catch((err) => setError(err.message));
  }, []);
  const filteredPatients = patients.filter((item) => `${item.nom} ${item.prenom} ${item.telephone}`.toLowerCase().includes(search.toLowerCase()));
  const filteredDoctors = doctors.filter((item) => !specialite || item.specialite === specialite);
  const savePatient = async (event: React.FormEvent) => {
    event.preventDefault();
    try {
      const created = await api.enregistrerPatient(patientForm);
      setPatients((current) => [...current, created].sort((a, b) => `${a.nom}${a.prenom}`.localeCompare(`${b.nom}${b.prenom}`)));
      setPatient(created); setNewPatient(false); setSuccess("Le patient a bien été enregistré."); setError("");
    } catch (err) { setError(err instanceof ApiError ? err.message : "Enregistrement impossible."); }
  };
  const submit = async () => {
    if (!patient || !selected || !motif.trim()) {
      setError("Sélectionnez un patient, un créneau et renseignez le motif.");
      return;
    }
    setLoading(true); setError("");
    try {
      await api.prendreRendezVousPourPatient(patient.id, selected.id, motif);
      setSuccess("Le rendez-vous a bien été confirmé."); setStep(4);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Réservation impossible.");
      setReloadSlots((current) => current + 1); setSelected(undefined); setStep(3);
    } finally { setLoading(false); }
  };
  const doctor = doctors.find((item) => item.id === doctorId);
  if (success && step === 4 && selected && patient) {
    return <div className="page secretary-page booking-page"><section className="table-card secretary-success success-state"><span><Icon name="check" size={32} /></span><h2>Le rendez-vous de {patient.prenom} {patient.nom} est confirmé</h2><p>Le rendez-vous a bien été enregistré dans le planning du cabinet.</p><div className="secretary-success-recap"><div><small>Patient</small><strong>{patient.prenom} {patient.nom}</strong></div><div><small>Médecin</small><strong>Dr. {doctor?.prenom} {doctor?.nom}</strong></div><div><small>Date et heure</small><strong>{formatDate(selected.date)} à {selected.heure_debut.slice(0, 5)}</strong></div></div><div className="modal-actions"><Button variant="secondary" onClick={() => navigate("secPlanning", selected.date)}>Voir le planning</Button><Button onClick={() => { setSuccess(""); setStep(1); setPatient(undefined); setSelected(undefined); setMotif(""); setError(""); }}>Nouveau rendez-vous</Button></div></section></div>;
  }
  return <div className="page secretary-page booking-page"><div className="page-heading"><span className="kicker">Accueil téléphonique</span><h1>Nouveau rendez-vous</h1><p>Réservez un créneau pour un patient du cabinet.</p></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}{success && step === 4 && <div className="success-banner"><Icon name="check" size={18} />{success}</div>}<IndicateurProgression etapes={["Patient", "Médecin", "Créneau", "Confirmation"]} etapeActuelle={step} />{step === 1 && <section className="table-card secretary-step"><h2>Choisissez le patient</h2><p className="intro">Sélectionnez un patient enregistré dans le cabinet.</p><div className="search-field"><input aria-label="Rechercher un patient" placeholder="Nom, prénom ou téléphone" value={search} onChange={(event) => setSearch(event.target.value)} /></div><div className="patient-results">{filteredPatients.map((item) => <button className={patient?.id === item.id ? "selected" : ""} key={item.id} onClick={() => setPatient(item)}><span>{item.prenom[0]}{item.nom[0]}</span><div><strong>{item.prenom} {item.nom}</strong><small>{item.telephone}</small></div><i>{patient?.id === item.id ? "✓" : ""}</i></button>)}</div><Button variant="secondary" onClick={() => setNewPatient(true)}>+ Enregistrer un nouveau patient sans compte</Button><div className="step-actions"><Button disabled={!patient} onClick={() => setStep(2)}>Continuer <Icon name="chevron" size={18} /></Button></div></section>}{step === 2 && <section className="table-card secretary-step"><h2>Choisissez le médecin</h2><div className="filter-row"><select aria-label="Filtrer par spécialité" value={specialite} onChange={(event) => setSpecialite(event.target.value)}>  <option value="">Toutes les spécialités</option>{[...new Set(doctors.map((item) => item.specialite))].map((value) => <option key={value}>{value}</option>)}</select></div><div className="doctor-cards">{filteredDoctors.map((item) => <button className={doctorId === item.id ? "doctor-card selected" : "doctor-card"} key={item.id} onClick={() => setDoctorId(item.id)}><span className="doctor-initials">{item.prenom[0]}{item.nom[0]}</span><strong>Dr. {item.prenom} {item.nom}</strong><small>{item.specialite}</small></button>)}</div><div className="step-actions"><Button variant="secondary" onClick={() => setStep(1)}>Retour</Button><Button disabled={!doctorId} onClick={() => setStep(3)}>Continuer <Icon name="chevron" size={18} /></Button></div></section>}{step === 3 && <section className="table-card secretary-step"><h2>Choisissez un créneau</h2><SelecteurCreneau medecinId={doctorId} value={selected} onChange={(slot) => setSelected(slot)} reloadKey={reloadSlots} /><div className="step-actions"><Button variant="secondary" onClick={() => setStep(2)}>Retour</Button><Button disabled={!selected} onClick={() => setStep(4)}>Continuer <Icon name="chevron" size={18} /></Button></div></section>}{step === 4 && <section className="table-card secretary-step confirmation-panel"><h2>Confirmez le rendez-vous</h2><div className="secretary-recap"><div><small>Patient</small><strong>{patient?.prenom} {patient?.nom}</strong></div><div><small>Médecin</small><strong>Dr. {doctor?.prenom} {doctor?.nom}</strong></div><div><small>Date et heure</small><strong>{selected ? `${formatDate(selected.date)} à ${selected.heure_debut.slice(0, 5)}` : "Aucun créneau sélectionné"}</strong></div></div><div className="reason-field"><Field label="Motif" placeholder="Motif du rendez-vous" required value={motif} onChange={setMotif} /></div><div className="step-actions"><Button variant="secondary" onClick={() => setStep(3)}>Retour</Button><Button disabled={loading || !selected || !patient || !motif.trim()} onClick={submit}>{loading ? "Confirmation..." : "Confirmer le rendez-vous"} <Icon name="check" size={18} /></Button></div></section>}{newPatient && <div className="modal-overlay"><form className="modal new-patient-modal" onSubmit={savePatient}><button className="modal-close" type="button" onClick={() => setNewPatient(false)}><Icon name="close" /></button><h2>Nouveau patient</h2><p>Le patient sera enregistré sans compte, comme prévu par la conception.</p><div className="form-grid compact"><Field label="Nom" required value={patientForm.nom} onChange={(value) => setPatientForm({ ...patientForm, nom: value })} /><Field label="Prénom" required value={patientForm.prenom} onChange={(value) => setPatientForm({ ...patientForm, prenom: value })} /><Field label="Téléphone" required value={patientForm.telephone} onChange={(value) => setPatientForm({ ...patientForm, telephone: value })} /><Field label="E-mail (facultatif)" type="email" value={patientForm.email} onChange={(value) => setPatientForm({ ...patientForm, email: value })} /><Field label="Date de naissance" type="date" required value={patientForm.date_naissance} onChange={(value) => setPatientForm({ ...patientForm, date_naissance: value })} /><Field label="Adresse" value={patientForm.adresse} onChange={(value) => setPatientForm({ ...patientForm, adresse: value })} /></div><Button type="submit">Enregistrer le patient</Button></form></div>}</div>;
}

function DoctorPlanning({ navigate, initialDate, onConsult, onReport }: { navigate: (screen: Screen, date?: string) => void; initialDate?: string; onConsult: (item: import("./api").PlanningMedecin) => void; onReport: (item: import("./api").PlanningMedecin) => void }) {
  const [date, setDate] = useState(initialDate ?? dateIso(new Date()));
  const [view, setView] = useState<"jour" | "semaine">("jour");
  const [data, setData] = useState<import("./api").PlanningMedecinReponse>();
  const [upcoming, setUpcoming] = useState<import("./api").ProchainRendezVous[]>([]);
  const [error, setError] = useState("");
  const load = async () => {
    try {
      setData(view === "jour" ? await api.planningMedecin(date) : await api.planningMedecinSemaine(date));
      setError("");
    } catch (err) { setError(err instanceof ApiError ? err.message : "Chargement du planning impossible."); }
  };
  useEffect(() => { load(); }, [date, view]);
  useEffect(() => { if (initialDate) setDate(initialDate); }, [initialDate]);
  useEffect(() => {
    if (view === "jour" && data?.rendez_vous.length === 0) api.prochainsRendezVous(5, date).then(setUpcoming).catch(() => setUpcoming([]));
  }, [date, view, data?.rendez_vous.length]);
  const moveDate = (amount: number) => setDate(addDays(date, view === "semaine" ? amount * 7 : amount));
  const prochainJourOuvre = () => { let prochain = new Date(`${date}T12:00:00`); do prochain.setDate(prochain.getDate() + 1); while (prochain.getDay() === 0 || prochain.getDay() === 6); setDate(dateIso(prochain)); };
  const action = (item: import("./api").PlanningMedecin) => {
    if (item.statut === "CONFIRME") { onConsult(item); navigate("doctorConsultation"); }
    if (item.statut === "TERMINE") { onReport(item); navigate("doctorReport"); }
  };
  const message = data && (estWeekend(date)
    ? <><h2>Le cabinet est fermé ce jour-là</h2><p>Aucun créneau n'est ouvert le week-end.</p><Button onClick={prochainJourOuvre}>Aller au prochain jour ouvré</Button></>
    : data.creneaux_ouverts === 0
      ? <><h2>Aucun créneau n'est ouvert ce jour-là</h2><p>Le médecin n'a aucun créneau ouvert pour cette date.</p></>
      : data.rendez_vous.length === 0
        ? <><h2>Aucun rendez-vous prévu ce jour-là</h2><p>{data.creneaux_libres} créneau{data.creneaux_libres > 1 ? "x" : ""} libre{data.creneaux_libres > 1 ? "s" : ""}</p></>
        : null);
  const semaine = Array.from({ length: 5 }, (_, index) => addDays(dateIso(new Date(`${date}T12:00:00`)), index - new Date(`${date}T12:00:00`).getDay() + 1));
  const titreProchains = date === dateIso(new Date()) ? "Mes prochains rendez-vous" : `Prochains rendez-vous après le ${formatDate(date)}`;
  return <div className="page secretary-page doctor-page"><div className="page-heading"><span className="kicker">Espace médecin</span><h1>Bonjour Dr. {api.utilisateur()?.nom}</h1><p>Voici votre planning et vos consultations.</p></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}<div className="planning-toolbar"><div className="date-nav"><button onClick={() => moveDate(-1)}>‹</button><strong>{view === "jour" ? formatDate(date) : `Semaine du ${formatDate(semaine[0])}`}</strong><button onClick={() => moveDate(1)}>›</button><Button variant="secondary" onClick={() => setDate(dateIso(new Date()))}>Aujourd’hui</Button></div><div className="view-toggle"><button className={view === "jour" ? "active" : ""} onClick={() => setView("jour")}>Jour</button><button className={view === "semaine" ? "active" : ""} onClick={() => setView("semaine")}>Semaine</button></div></div><div className="doctor-counters"><div><strong>{data?.a_venir ?? 0}</strong><span>À venir</span></div><div><strong>{data?.termines ?? 0}</strong><span>Terminés</span></div><div><strong>{data?.absents ?? 0}</strong><span>Absents</span></div></div>{view === "semaine" ? <section className="doctor-week">{semaine.map((jour) => <div className="doctor-week-day" key={jour}><header><strong>{formatDate(jour).split(" ")[0]}</strong><small>{formatDate(jour).slice(0, 5)}</small></header>{data?.rendez_vous.filter((item) => item.date === jour).map((item) => <button key={item.id} onClick={() => action(item)}><strong>{item.heure.slice(0, 5)}</strong><span>{item.patient_prenom} {item.patient_nom}</span><Status value={item.statut} /></button>)}</div>)}</section> : message ? <><section className="empty-state secretary-closed"><Icon name="calendar" size={34} />{message}</section>{data?.rendez_vous.length === 0 && <section className="upcoming-card"><h2>{titreProchains}</h2>{upcoming.map((item) => <button key={item.id} onClick={() => navigate("doctorPlanning", item.date)}><strong>{formatDate(item.date)} · {item.heure.slice(0, 5)}</strong><span>{item.patient_prenom} {item.patient_nom} · {item.motif}</span><b>Voir ce jour</b></button>)}</section>}</> : <section className="doctor-list">{data?.rendez_vous.map((item) => <article className="doctor-appointment" key={item.id}><div className="doctor-time">{item.heure.slice(0, 5)}</div><div className="doctor-patient"><strong>{item.patient_prenom} {item.patient_nom}</strong><small>{item.patient_age} ans · {item.patient_telephone}</small><p>{item.motif}</p></div><Status value={item.statut} /><div className="doctor-action">{item.statut === "CONFIRME" && <Button onClick={() => action(item)}>Commencer la consultation</Button>}{item.statut === "TERMINE" && <button className="link-button" onClick={() => action(item)}>Voir le compte rendu</button>}</div></article>)}</section>}</div>;
}

function DoctorPatients({ navigate, onPatient }: { navigate: (screen: Screen) => void; onPatient: (patient: import("./api").PatientMedecin) => void }) {
  const [patients, setPatients] = useState<import("./api").PatientMedecin[]>([]);
  const [recherche, setRecherche] = useState("");
  const [error, setError] = useState("");
  useEffect(() => { api.patientsMedecin(recherche).then(setPatients).catch((err) => setError(err.message)); }, [recherche]);
  return <div className="page doctor-page"><div className="page-heading"><span className="kicker">Espace médecin</span><h1>Mes patients</h1><p>Patients ayant eu au moins un rendez-vous avec vous.</p></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}<div className="search-field"><input aria-label="Rechercher un patient" placeholder="Nom ou téléphone" value={recherche} onChange={(event) => setRecherche(event.target.value)} /></div><section className="doctor-patients-grid">{patients.map((patient) => { const statuts = [["terminé", patient.rendez_vous_termines], ["absent", patient.rendez_vous_absents], ["confirmé", patient.rendez_vous_confirmes], ["annulé", patient.rendez_vous_annules]].filter(([, nombre]) => nombre > 0).map(([nom, nombre]) => `${nombre} ${nom}${nombre === 1 ? "" : "s"}`).join(" · "); return <article className="doctor-patient-card" key={patient.id}><span className="doctor-initials">{patient.prenom[0]}{patient.nom[0]}</span><div><h2>{patient.prenom} {patient.nom}</h2><p>{patient.age} ans · {patient.telephone}</p><p>{patient.rendez_vous_total} rendez-vous : {statuts}{patient.derniere_consultation ? ` · dernière consultation le ${formatDate(patient.derniere_consultation.slice(0, 10))}` : ""}</p><p>{patient.prochain_rendez_vous ? `Prochain rendez-vous : ${formatDate(patient.prochain_rendez_vous)}` : "Aucun prochain rendez-vous"}</p><Button variant="secondary" onClick={() => { onPatient(patient); navigate("doctorHistory"); }}>Voir l'historique</Button></div></article>; })}</section></div>;
}

function DoctorHistory({ patient, navigate }: { patient: import("./api").PatientMedecin; navigate: (screen: Screen) => void }) {
  const [history, setHistory] = useState<import("./api").Consultation[]>([]);
  const [error, setError] = useState("");
  useEffect(() => { api.historiquePatient(patient.id).then(setHistory).catch((err) => setError(err instanceof ApiError ? err.message : "Historique indisponible.")); }, [patient.id]);
  return <div className="page doctor-page"><div className="page-heading"><button className="back-link" onClick={() => navigate("doctorPatients")}>‹ Retour à mes patients</button><span className="kicker">Historique du patient</span><h1>{patient.prenom} {patient.nom}</h1><p>{patient.age} ans · {patient.telephone}</p></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}<section className="doctor-history-list">{history.length === 0 ? <div className="empty-state"><h2>Aucun rendez-vous enregistré</h2></div> : history.map((item) => <article className="table-card history-detail" key={item.id}><strong>{formatDate(item.date)} à {item.heure?.slice(0, 5)} · {item.motif}</strong><Status value={item.statut ?? "CONFIRME"} />{item.statut === "TERMINE" ? <><p><b>Diagnostic :</b> {item.diagnostic}</p><p><b>Prescription :</b> {item.prescription || "Aucune"}</p><p><b>Observations :</b> {item.observations || "Aucune"}</p></> : item.statut === "CONFIRME" ? <p>À venir</p> : null}</article>)}</section></div>;
}

function DoctorConsultation({ item, navigate }: { item: import("./api").PlanningMedecin; navigate: (screen: Screen) => void }) {
  const [diagnostic, setDiagnostic] = useState("");
  const [prescription, setPrescription] = useState("");
  const [observations, setObservations] = useState("");
  const [history, setHistory] = useState<import("./api").Consultation[]>([]);
  const [showHistory, setShowHistory] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  useEffect(() => { api.historiquePatient(item.patient_id).then(setHistory).catch((err) => setError(err instanceof ApiError ? err.message : "Historique indisponible.")); }, [item.patient_id]);
  const submit = async (event: React.FormEvent) => { event.preventDefault(); try { await api.creerConsultation({ rendez_vous_id: item.id, diagnostic, prescription, observations }); setSuccess("Consultation enregistrée"); setTimeout(() => navigate("doctorPlanning"), 500); } catch (err) { setError(err instanceof ApiError ? err.message : "Consultation impossible."); } };
  return <div className="page doctor-page"><div className="page-heading"><button className="back-link" onClick={() => navigate("doctorPlanning")}>‹ Retour au planning</button><span className="kicker">Fiche de consultation</span><h1>{item.patient_prenom} {item.patient_nom}</h1><p>{item.patient_age} ans · {item.patient_telephone} · {item.heure.slice(0, 5)} · {item.motif}</p></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}{success && <div className="success-banner"><Icon name="check" size={18} />{success}</div>}<div className="consultation-layout"><form className="table-card consultation-form" onSubmit={submit}><h2>Compte rendu</h2><Field label="Diagnostic" required placeholder="Saisissez le diagnostic" value={diagnostic} onChange={setDiagnostic} /><Field label="Prescription" placeholder="Prescription éventuelle" value={prescription} onChange={setPrescription} /><label className="field"><span>Observations</span><textarea placeholder="Observations" value={observations} onChange={(event) => setObservations(event.target.value)} /></label><div className="step-actions"><Button variant="secondary" onClick={() => navigate("doctorPlanning")}>Retour</Button><Button type="submit" disabled={!diagnostic.trim()}>Valider la consultation</Button></div></form><aside className={`history-panel ${showHistory ? "open" : ""}`}><button className="history-toggle" onClick={() => setShowHistory(!showHistory)}>Historique du patient <span>{showHistory ? "−" : "+"}</span></button>{showHistory && <div>{history.length === 0 ? <p>Aucun rendez-vous passé avec ce médecin.</p> : history.filter((consultation) => consultation.statut === "TERMINE").map((consultation) => <div className="history-item" key={consultation.id}><strong>{formatDate(consultation.date)}</strong><p>{consultation.diagnostic}</p><small>{consultation.prescription || "Sans prescription"}</small></div>)}</div>}</aside></div></div>;
}

function DoctorReport({ item, navigate }: { item: import("./api").PlanningMedecin; navigate: (screen: Screen) => void }) {
  const [report, setReport] = useState<import("./api").Consultation>();
  const [error, setError] = useState("");
  useEffect(() => { api.compteRendu(item.id).then(setReport).catch((err) => setError(err instanceof ApiError ? err.message : "Compte rendu indisponible.")); }, [item.id]);
  return <div className="page doctor-page"><div className="page-heading"><button className="back-link" onClick={() => navigate("doctorPlanning")}>‹ Retour au planning</button><span className="kicker">Compte rendu</span><h1>{item.patient_prenom} {item.patient_nom}</h1><p>{item.patient_age} ans · {item.heure.slice(0, 5)} · {item.motif}</p></div>{error && <div className="error-alert"><span>!</span><strong>{error}</strong></div>}{report && <section className="table-card report-card"><div><small>Diagnostic</small><p>{report.diagnostic}</p></div><div><small>Prescription</small><p>{report.prescription || "Aucune prescription"}</p></div><div><small>Observations</small><p>{report.observations || "Aucune observation"}</p></div></section>}</div>;
}

export default function App() {
  const [screen, setScreen] = useState<Screen>("login");
  const [user, setUser] = useState<Utilisateur | null>(() => api.utilisateur());
  const [planningDate, setPlanningDate] = useState<string>();
  const [doctorAppointment, setDoctorAppointment] = useState<import("./api").PlanningMedecin>();
  const [doctorPatient, setDoctorPatient] = useState<import("./api").PatientMedecin>();
  const navigate: Navigate = (next, date) => {
    if (next === "login") { setUser(null); setScreen("login"); return; }
    if (next === "register") { setScreen("register"); return; }
    if (!api.estConnecte() || !user) { setScreen("login"); return; }
    if (user.role === "PATIENT" && ["secPlanning", "secBooking", "secSlots", "doctorPlanning", "doctorPatients", "doctorHistory", "doctorConsultation", "doctorReport"].includes(next)) { setScreen("login"); return; }
    if (user.role === "SECRETAIRE" && ["home", "booking", "appointments"].includes(next)) { setScreen("login"); return; }
    if (user.role !== "MEDECIN" && ["doctorPlanning", "doctorPatients", "doctorHistory", "doctorConsultation", "doctorReport"].includes(next)) { setScreen("login"); return; }
    if (next === "secPlanning" || next === "doctorPlanning") setPlanningDate(date);
    setScreen(next);
  };
  useEffect(() => {
    if (user && screen === "login") setScreen(user.role === "PATIENT" ? "home" : user.role === "SECRETAIRE" ? "secPlanning" : "doctorPlanning");
  }, [user, screen]);
  if (screen === "login") return <Login navigate={(next) => { const stored = api.utilisateur(); setUser(stored); navigate(next); }} />;
  if (screen === "register") return <Register navigate={navigate} onAuthenticated={setUser} />;
  if (!user) return <Login navigate={(next) => { setUser(api.utilisateur()); navigate(next); }} />;
  if (user.role === "SECRETAIRE") return <AppShell screen={screen} navigate={navigate} user={user}>{screen === "secPlanning" && <SecretaryPlanning navigate={navigate} initialDate={planningDate} />}{screen === "secSlots" && <SecretarySlots />}{screen === "secBooking" && <SecretaryBooking navigate={navigate} />}</AppShell>;
  if (user.role === "MEDECIN") return <AppShell screen={screen} navigate={navigate} user={user}>{screen === "doctorPlanning" && <DoctorPlanning navigate={navigate} initialDate={planningDate} onConsult={setDoctorAppointment} onReport={setDoctorAppointment} />}{screen === "doctorPatients" && <DoctorPatients navigate={navigate} onPatient={setDoctorPatient} />}{screen === "doctorHistory" && doctorPatient && <DoctorHistory patient={doctorPatient} navigate={navigate} />}{screen === "doctorConsultation" && doctorAppointment && <DoctorConsultation item={doctorAppointment} navigate={navigate} />}{screen === "doctorReport" && doctorAppointment && <DoctorReport item={doctorAppointment} navigate={navigate} />}</AppShell>;
  if (user.role !== "PATIENT") return <Login navigate={(next) => { setUser(api.utilisateur()); navigate(next); }} />;
  return <AppShell screen={screen} navigate={navigate} user={user}>{screen === "home" && <Home navigate={navigate} user={user} />}{screen === "booking" && <Booking navigate={navigate} />}{screen === "appointments" && <Appointments navigate={navigate} />}</AppShell>;
}
