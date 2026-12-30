import type { ReactNode } from "react";

type IndicateurProgressionProps = {
  etapes: string[];
  etapeActuelle: number;
};

export function IndicateurProgression({ etapes, etapeActuelle }: IndicateurProgressionProps) {
  return (
    <div className="progress">
      {etapes.map((etape, index) => (
        <div className="progress-item" key={etape}>
          <div className={`progress-step ${etapeActuelle >= index + 1 ? "done" : ""}`}>
            <div className="progress-dot">{etapeActuelle > index + 1 ? "✓" : index + 1}</div>
            <span>{etape}</span>
          </div>
          {index < etapes.length - 1 && <div className={`progress-line ${etapeActuelle > index + 1 ? "done" : ""}`} />}
        </div>
      ))}
    </div>
  );
}
