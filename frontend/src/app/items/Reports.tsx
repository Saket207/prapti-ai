"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { HandoverPass } from "@/components/HandoverPass";
import { MatchList } from "@/components/MatchList";
import { Strike } from "@/components/ui/Strike";
import { api, type Claim, type Item, type Match } from "@/lib/api";
import { STATUS_TEXT, itemName, message, niceDate, placeName } from "@/lib/words";

const STEPS = { lost: ["lost", "matched", "returned"], found: ["found", "matched", "returned"] } as const;

function Progress({ item }: { item: Item }) {
  const steps = STEPS[item.kind];
  const now = steps.indexOf(item.status as never);
  return (
    <ol className="progress">
      {steps.map((s, n) => <li key={s} data-done={n <= now} aria-current={n === now ? "step" : undefined}>{STATUS_TEXT[s]}</li>)}
    </ol>
  );
}

function Report({ item, claim, onChange }: { item: Item; claim?: Claim; onChange: () => void }) {
  const [matches, setMatches] = useState<Match[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");

  const look = async () => {
    setBusy(true); setProblem("");
    try {
      setMatches(await api.matches(item.id));
    } catch (error) {
      setProblem(message(error));
    } finally {
      setBusy(false);
    }
  };

  return (
    <li className="report">
      <div className="report-row">
        {item.blurred_image_url
          ? <img src={item.blurred_image_url} alt={item.description ?? itemName(item)} />
          : <div className="no-photo small-print">No photo</div>}
        <div className="report-main">
          <p className="small-print">{item.kind === "lost" ? "You lost" : "You found"}, {niceDate(item.event_time)}</p>
          <h2>{itemName(item)}</h2>
          <p>{item.description && <>{item.description}. </>}{placeName(item.location_id)}</p>
          <Progress item={item} />
        </div>
        <div className="report-action">
          {item.kind === "lost" && item.status === "lost" && <button className="btn btn-small btn-sun" onClick={look} disabled={busy}>{busy ? "Looking" : "Look for matches"}</button>}
          {item.kind === "found" && item.status === "matched" && <Link className="btn btn-small btn-sun" href="/handover">Confirm the handover</Link>}
        </div>
      </div>
      {claim?.qr_token && <HandoverPass code={claim.qr_token} />}
      {problem && <p className="error" role="alert">{problem}</p>}
      {matches && (matches.length
        ? <MatchList lostId={item.id} matches={matches} onClaimed={onChange} />
        : <p className="note">No match yet. We will send you an email when there is a strong one.</p>)}
    </li>
  );
}

export function Reports() {
  const [data, setData] = useState<{ items: Item[]; claims: Claim[] } | null>(null);
  const [problem, setProblem] = useState("");

  const load = useCallback(() => {
    Promise.all([api.myItems(), api.myClaims()])
      .then(([items, claims]) => { setData({ items, claims }); setProblem(""); })
      .catch((error) => setProblem(message(error)));
  }, []);
  useEffect(load, [load]);

  if (problem) return <div className="sheet"><p className="error" role="alert">{problem}</p><p><button className="btn btn-small" onClick={load}>Try again</button></p></div>;
  if (!data) return <div className="sheet waiting"><Strike label="Opening your reports" /></div>;
  if (!data.items.length) {
    return (
      <div className="sheet sign-first">
        <h2>Nothing here yet</h2>
        <p>That is good news. When you lose or find something, you will see it here.</p>
        <div className="hero-actions">
          <Link href="/lost" className="btn btn-main">I lost something</Link>
          <Link href="/found" className="btn btn-sun">I found something</Link>
        </div>
      </div>
    );
  }
  return (
    <ul className="reports">
      {data.items.map((item) => (
        <Report key={item.id} item={item} claim={data.claims.find((c) => c.lost_item_id === item.id && c.verified && !c.returned)} onChange={load} />
      ))}
    </ul>
  );
}
