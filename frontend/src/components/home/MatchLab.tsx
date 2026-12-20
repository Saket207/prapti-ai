"use client";

import { useState } from "react";

import { Matchbox } from "@/components/ui/Matchbox";
import { BOXES } from "@/data/boxes";
import examples from "@/data/showcase.json";
import { placeName } from "@/lib/words";

function Meter({ label, value }: { label: string; value: number }) {
  return (
    <div className="meter">
      <span>{label}</span>
      <i><b style={{ width: `${Math.max(3, value * 100)}%` }} /></i>
    </div>
  );
}

export function MatchLab() {
  const [pick, setPick] = useState(0);
  const lost = examples[pick];
  const [best, ...others] = lost.top;
  return (
    <section className="lab">
      <div className="shell">
        <div className="section-head">
          <h2>Pick a lost item. See what Prapti finds.</h2>
          <p>These answers come from the real model. It compared each item with {lost.compared} sample items.</p>
        </div>
        <div className="lab-picks" role="group" aria-label="Lost items">
          {examples.map((e, n) => (
            <button key={e.id} aria-pressed={n === pick} onClick={() => setPick(n)} aria-label={BOXES[e.id].name}>
              <img src={`/items/${e.id}.webp`} alt="" />
            </button>
          ))}
        </div>
        <div className="lab-board" key={lost.id}>
          <figure className="lab-lost">
            <img src={`/items/${lost.id}.webp`} alt={BOXES[lost.id].name} />
            <figcaption>
              <span className="small-print">The owner writes</span>
              <q>{lost.words}</q>
              <span>Lost near: {placeName(lost.place)}</span>
            </figcaption>
          </figure>
          <div className="lab-link" aria-hidden="true"><svg viewBox="0 0 120 40"><path d="M4 20h100M92 8l14 12-14 12" /></svg></div>
          <div className="lab-best">
            <Matchbox box={BOXES[best.picture]} top={placeName(best.place)} inside="A very strong match" open alt={best.words} />
          </div>
          <div className="lab-why">
            <span className="small-print">The finder wrote</span>
            <q>{best.words}</q>
            <Meter label="Photos agree" value={best.visual} />
            <Meter label="Words agree" value={best.text} />
            <p className="hint">Next in the list, far behind:</p>
            <ul className="lab-others">
              {others.map((o) => (
                <li key={o.picture}>
                  <img src={`/items/${o.picture}.webp`} alt="" />
                  <span>{BOXES[o.picture].name}<br /><small>{o.score < 0.5 ? "Too different, not shown to the owner" : "Shown as a possible match"}</small></span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
}
