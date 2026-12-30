import { useEffect, useMemo, useState } from "react";
import { api, type Creneau } from "../api";

type SelecteurCreneauProps = {
  medecinId?: number;
  value?: Creneau;
  onChange: (creneau: Creneau | undefined) => void;
  reloadKey?: number;
  moisInitial?: string;
  autoSelect?: boolean;
};

const jours = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"];

function dateIso(date: Date) {
  return date.toISOString().slice(0, 10);
}

function dateLocale(date: string) {
  return new Date(`${date}T12:00:00`);
}

function addMonths(value: Date, amount: number) {
  return new Date(value.getFullYear(), value.getMonth() + amount, 1, 12);
}

function monthKey(date: Date) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}`;
}

function monthBounds(date: Date) {
  return {
    debut: dateIso(new Date(date.getFullYear(), date.getMonth(), 1, 12)),
    fin: dateIso(new Date(date.getFullYear(), date.getMonth() + 1, 0, 12)),
  };
}

export function SelecteurCreneau({ medecinId, value, onChange, reloadKey = 0, moisInitial, autoSelect = true }: SelecteurCreneauProps) {
  const [mois, setMois] = useState(() => {
    const initial = moisInitial ? dateLocale(`${moisInitial}-01`) : new Date();
    return new Date(initial.getFullYear(), initial.getMonth(), 1, 12);
  });
  const [slots, setSlots] = useState<Creneau[]>([]);
  const [internalSelected, setInternalSelected] = useState<Creneau>();
  const [dateSelectionnee, setDateSelectionnee] = useState<string>();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const bounds = monthBounds(mois);
  useEffect(() => {
    if (!medecinId) {
      setSlots([]);
      setInternalSelected(undefined);
      setDateSelectionnee(undefined);
      setError("");
      if (autoSelect) onChange(undefined);
      return;
    }
    setLoading(true);
    setError("");
    api.creneauxLibres(medecinId, bounds.debut, bounds.fin)
      .then((items) => {
        setSlots(items);
        if (!value || !items.some((item) => item.id === value.id)) {
          setInternalSelected(undefined);
          setDateSelectionnee(items[0]?.date);
        }
      })
      .catch(() => {
        setSlots([]);
        setInternalSelected(undefined);
        setDateSelectionnee(undefined);
        setError("Impossible de charger les créneaux.");
        if (autoSelect) onChange(undefined);
      })
      .finally(() => setLoading(false));
  }, [medecinId, bounds.debut, bounds.fin, reloadKey]);

  const slotsByDate = useMemo(() => {
    const result: Record<string, Creneau[]> = {};
    slots.forEach((slot) => (result[slot.date] ||= []).push(slot));
    return result;
  }, [slots]);
  const firstDay = new Date(mois.getFullYear(), mois.getMonth(), 1, 12);
  const offset = (firstDay.getDay() + 6) % 7;
  const numberOfDays = new Date(mois.getFullYear(), mois.getMonth() + 1, 0).getDate();
  const calendarDays = Array.from({ length: offset + numberOfDays }, (_, index) => {
    if (index < offset) return undefined;
    return dateIso(new Date(mois.getFullYear(), mois.getMonth(), index - offset + 1, 12));
  });
  const monthLabel = new Intl.DateTimeFormat("fr-FR", { month: "long", year: "numeric" }).format(mois);
  const activeSlot = value || internalSelected;
  const selectedDate = activeSlot?.date || dateSelectionnee;
  const selectedSlots = selectedDate ? slotsByDate[selectedDate] || [] : [];
  const groups = [
    { label: "Matin", slots: selectedSlots.filter((slot) => slot.heure_debut < "12:00:00") },
    { label: "Après-midi", slots: selectedSlots.filter((slot) => slot.heure_debut >= "12:00:00") },
  ];

  return (
    <div className="slot-selector">
      <section className="slot-calendar">
        <div className="slot-selector-heading">
          <strong>{monthLabel.charAt(0).toUpperCase() + monthLabel.slice(1)}</strong>
          <div>
            <button type="button" aria-label="Mois précédent" onClick={() => setMois((current) => addMonths(current, -1))}>‹</button>
            <button type="button" aria-label="Mois suivant" onClick={() => setMois((current) => addMonths(current, 1))}>›</button>
          </div>
        </div>
        <div className="slot-weekdays">{jours.map((jour) => <span key={jour}>{jour}</span>)}</div>
        <div className="slot-calendar-grid">
          {calendarDays.map((date, index) => {
            const available = date ? slotsByDate[date]?.length > 0 : false;
            const past = date ? date < dateIso(new Date()) : false;
            return date ? (
              <button
                type="button"
                key={date}
                className={`${available ? "available" : "unavailable"} ${selectedDate === date ? "selected" : ""}`}
                disabled={!available || past}
                onClick={() => { setDateSelectionnee(date); setInternalSelected(undefined); onChange(undefined); }}
              >
                {Number(date.slice(8, 10))}
              </button>
            ) : <span className="calendar-empty" key={`empty-${index}`} />;
          })}
        </div>
      </section>
      <section className="slot-hours">
        <div className="slot-hours-heading">
          <strong>{selectedDate ? new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long" }).format(dateLocale(selectedDate)) : "Sélectionnez un jour"}</strong>
          {loading && <small>Chargement...</small>}
        </div>
        {!loading && error ? (
          <p className="slot-selector-empty">{error}</p>
        ) : !loading && groups.every((group) => group.slots.length === 0) ? (
          <p className="slot-selector-empty">Aucun créneau libre ce jour.</p>
        ) : groups.map((group) => group.slots.length > 0 && (
          <div className="slot-hour-group" key={group.label}>
            <span>{group.label}</span>
            <div className="slot-hour-buttons">
              {group.slots.map((slot) => <button type="button" className={activeSlot?.id === slot.id ? "selected" : ""} key={slot.id} onClick={() => { setInternalSelected(slot); onChange(slot); }}>{slot.heure_debut.slice(0, 5)}</button>)}
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
