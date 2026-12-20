import type { CSSProperties, ReactNode } from "react";

import type { Box } from "@/data/boxes";

interface Props {
  box: Box;
  /** small line above the picture */
  top: string;
  /** what is written in the tray */
  inside: ReactNode;
  /** a real photo fills the label, a cut-out stands on rays */
  photo?: string | null;
  open?: boolean;
  alt?: string;
}

export function Matchbox({ box, top, inside, photo, open, alt = "" }: Props) {
  return (
    <div className="mb" data-opens data-open={open} style={{ "--c": box.c, "--r": box.r, "--t": box.t ?? "var(--ink)" } as CSSProperties}>
      <div className="mb-tray"><div>{inside}</div></div>
      <div className="mb-sleeve">
        <div className="mb-label">
          <div className="mb-top">{top}</div>
          <div className={photo === undefined ? "mb-pic" : "mb-pic is-photo"}>
            {photo !== null && <img src={photo ?? `/items/${box.id}.webp`} alt={alt} loading="lazy" decoding="async" draggable={false} />}
          </div>
          <div className="mb-name">{box.name}</div>
        </div>
      </div>
    </div>
  );
}
