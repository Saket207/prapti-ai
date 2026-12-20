"use client";

import Link from "next/link";
import { useEffect, useRef, useState, type CSSProperties } from "react";

import results from "@/data/results.json";

/** One matchstick for each test item. It burns when the model finds the right item. */
export function Matchsticks() {
  const [version, setVersion] = useState<"old" | "new">("old");
  const box = useRef<HTMLDivElement>(null);
  const touched = useRef(false);
  const r = results[version];

  useEffect(() => {
    const watcher = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      watcher.disconnect();
      setTimeout(() => { if (!touched.current) setVersion("new"); }, 1400);
    }, { threshold: 0.45 });
    watcher.observe(box.current!);
    return () => watcher.disconnect();
  }, []);

  const choose = (v: "old" | "new") => { touched.current = true; setVersion(v); };

  return (
    <section className="sticks">
      <div className="shell">
        <div className="section-head">
          <h2>We lost {results.items} things to test it.</h2>
          <p>Each matchstick is one lost item in our test. A big flame means that the right item came first in the list.</p>
        </div>
        <div className="sticks-grid" ref={box}>
          <div>
            <div className="switch" role="group" aria-label="Version">
              <button aria-pressed={version === "old"} onClick={() => choose("old")}>First version</button>
              <button aria-pressed={version === "new"} onClick={() => choose("new")}>Prapti today</button>
            </div>
            <div className="stick-field" role="img" aria-label={`${r.firstCount} of ${results.items} right items came first, ${r.top3Count} were in the top three`}>
              {Array.from({ length: results.items }, (_, i) => (
                <i key={i} data-lit={i < r.firstCount ? "first" : i < r.top3Count ? "top" : "no"} style={{ "--i": i } as CSSProperties} />
              ))}
            </div>
            <ul className="legend">
              <li><i data-lit="first" /><span>Right item is first: <b>{r.firstCount}</b></span></li>
              <li><i data-lit="top" /><span>Second or third: <b>{r.top3Count - r.firstCount}</b></span></li>
              <li><i data-lit="no" /><span>Not in the top three: <b>{results.items - r.top3Count}</b></span></li>
            </ul>
          </div>
          <div className="sticks-side">
            <p className="big-number"><b>{r.top3}%</b> of the right items are in the top three.</p>
            <p className="big-number is-second"><b>{r.first}%</b> are in first place.</p>
            <p>
              It is not perfect, and no photo matcher is. Two black wallets can look the same. So Prapti shows up to three
              matches, and the owner must still answer the finder&rsquo;s question.
            </p>
            <Link href="/how-it-works#test">See how we tested it</Link>
          </div>
        </div>
      </div>
    </section>
  );
}
