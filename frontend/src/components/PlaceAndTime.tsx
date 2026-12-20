"use client";

import { PLACES } from "@/lib/words";

/** The current time in the format of a datetime-local field */
export const localNow = () => new Date(Date.now() - new Date().getTimezoneOffset() * 60_000).toISOString().slice(0, 16);

interface Props {
  verb: "lost" | "found";
  place: string;
  time: string;
  onPlace: (value: string) => void;
  onTime: (value: string) => void;
}

export function PlaceAndTime({ verb, place, time, onPlace, onTime }: Props) {
  return (
    <div className="two">
      <div className="field">
        <label htmlFor="place">{verb === "lost" ? "Where did you last have it?" : "Where did you find it?"}</label>
        <select id="place" className="input" required value={place} onChange={(e) => onPlace(e.target.value)}>
          <option value="" disabled>Choose a place</option>
          {PLACES.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
        </select>
      </div>
      <div className="field">
        <label htmlFor="time">When, about?</label>
        <input id="time" className="input" type="datetime-local" value={time} onChange={(e) => onTime(e.target.value)} />
      </div>
    </div>
  );
}
