"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { Strike } from "@/components/ui/Strike";
import { api, type Item, type Stats, type Status } from "@/lib/api";
import { DEMO_PEOPLE, IS_DEMO, chooseDemoPerson } from "@/lib/session";
import { PLACES, STATUS_TEXT, itemName, message, niceDate, placeName } from "@/lib/words";

const STATUSES = Object.keys(STATUS_TEXT) as Status[];

export function Desk() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [items, setItems] = useState<Item[]>([]);
  const [kind, setKind] = useState("");
  const [status, setStatus] = useState("");
  const [place, setPlace] = useState("");
  const [problem, setProblem] = useState("");
  const [original, setOriginal] = useState<{ item: Item; url: string } | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);

  const load = useCallback(() => {
    const filter = new URLSearchParams(Object.entries({ kind, status, location_id: place }).filter(([, v]) => v));
    Promise.all([api.stats(), api.allItems(`?${filter}`)])
      .then(([s, i]) => { setStats(s); setItems(i); setProblem(""); })
      .catch((error) => setProblem(message(error)));
  }, [kind, status, place]);
  useEffect(load, [load]);

  const run = (work: Promise<unknown>) => work.catch((error) => setProblem(message(error)));

  if (problem && !stats) {
    return (
      <div className="sheet sign-first">
        <h2>Only for the campus desk</h2>
        <p>{problem}</p>
        {IS_DEMO && <button className="btn btn-sun" onClick={() => chooseDemoPerson(DEMO_PEOPLE[2].token)}>Continue as the campus desk</button>}
      </div>
    );
  }
  if (!stats) return <div className="sheet waiting"><Strike label="Opening the desk" /></div>;

  const most = Math.max(1, ...stats.by_location.map((p) => p.lost + p.found));
  return (
    <>
      <dl className="tiles">
        {STATUSES.map((s) => <div key={s} data-status={s}><dt>{STATUS_TEXT[s]}</dt><dd>{stats.by_status[s]}</dd></div>)}
      </dl>
      <div className="sheet places-chart">
        <h2>Where things get lost and found</h2>
        <p className="legend-inline"><span data-kind="lost">Lost</span><span data-kind="found">Found</span></p>
        <ul>
          {stats.by_location.map((p) => (
            <li key={p.location_id}>
              <span>{placeName(p.location_id)}</span>
              <span className="bar" title={`${p.lost} lost, ${p.found} found`}>
                {p.lost > 0 && <i data-kind="lost" style={{ width: `${(p.lost / most) * 100}%` }} />}
                {p.found > 0 && <i data-kind="found" style={{ width: `${(p.found / most) * 100}%` }} />}
              </span>
              <b>{p.lost + p.found}</b>
            </li>
          ))}
        </ul>
      </div>

      <div className="sheet">
        <div className="filters">
          <h2>All reports</h2>
          <select className="input" aria-label="Lost or found" value={kind} onChange={(e) => setKind(e.target.value)}><option value="">Lost and found</option><option value="lost">Lost</option><option value="found">Found</option></select>
          <select className="input" aria-label="Status" value={status} onChange={(e) => setStatus(e.target.value)}><option value="">Every status</option>{STATUSES.map((s) => <option key={s} value={s}>{STATUS_TEXT[s]}</option>)}</select>
          <select className="input" aria-label="Place" value={place} onChange={(e) => setPlace(e.target.value)}><option value="">Every place</option>{PLACES.map((p) => <option key={p.id} value={p.id}>{placeName(p.id)}</option>)}</select>
        </div>
        {problem && <p className="error" role="alert">{problem}</p>}
        {!items.length && <p className="note">No report fits this filter.</p>}
        <ul className="desk-list">
          {items.map((item) => (
            <li key={item.id}>
              {item.blurred_image_url ? <img src={item.blurred_image_url} alt="" loading="lazy" /> : <div className="no-photo small-print">No photo</div>}
              <div>
                <b>{itemName(item)}</b>
                <p>{item.description}</p>
                <p className="hint">{item.kind === "lost" ? "Lost" : "Found"}, {placeName(item.location_id)}, {niceDate(item.event_time)}</p>
              </div>
              <select className="input" aria-label={`Status of ${itemName(item)}`} value={item.status} onChange={(e) => run(api.changeStatus(item.id, e.target.value as Status).then(load))}>
                {STATUSES.filter((s) => s !== (item.kind === "lost" ? "found" : "lost")).map((s) => <option key={s} value={s}>{STATUS_TEXT[s]}</option>)}
              </select>
              {item.blurred_image_url && <button className="text-btn" onClick={() => run(api.originalPhoto(item.id).then((url) => { setOriginal({ item, url }); dialog.current?.showModal(); }))}>Original photo</button>}
            </li>
          ))}
        </ul>
      </div>

      <dialog ref={dialog} className="dialog" onClose={() => setOriginal(null)}>
        {original && (
          <>
            <h2>{itemName(original.item)}</h2>
            <p>The original photo. Use it only to solve a dispute. The link ends after 60 seconds.</p>
            <img src={original.url} alt="The original photo" />
            <form method="dialog"><button className="btn btn-small">Close</button></form>
          </>
        )}
      </dialog>
    </>
  );
}
