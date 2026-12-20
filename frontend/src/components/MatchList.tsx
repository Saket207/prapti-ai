"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";

import { HandoverPass } from "@/components/HandoverPass";
import { Matchbox } from "@/components/ui/Matchbox";
import { boxColor } from "@/data/boxes";
import { api, type Match } from "@/lib/api";
import { itemName, message, niceDate, placeName } from "@/lib/words";

const strength = (m: Match) => (m.strong ? "Very strong match" : m.score > 0.8 ? "Good match" : "Possible match");

/** Up to three matches. The owner opens one and answers the finder's question. */
export function MatchList({ lostId, matches, onClaimed }: { lostId: string; matches: Match[]; onClaimed?: () => void }) {
  const [chosen, setChosen] = useState<Match | null>(null);
  const [claim, setClaim] = useState<{ claim_id: string; question: string; attempts_left: number } | null>(null);
  const [answer, setAnswer] = useState("");
  const [code, setCode] = useState("");
  const [problem, setProblem] = useState("");
  const [busy, setBusy] = useState(false);
  const pass = useRef<HTMLDivElement>(null);

  useEffect(() => { if (code) pass.current?.scrollIntoView({ block: "center" }); }, [code]);

  const start = async (match: Match) => {
    setBusy(true); setProblem(""); setClaim(null); setAnswer(""); setChosen(match);
    try {
      setClaim(await api.startClaim(lostId, match.found_item.id));
    } catch (error) {
      setProblem(message(error));
    } finally {
      setBusy(false);
    }
  };

  const check = async (event: FormEvent) => {
    event.preventDefault();
    if (!claim) return;
    setBusy(true); setProblem("");
    try {
      const result = await api.answer(claim.claim_id, answer);
      if (result.verified && result.qr_token) {
        setCode(result.qr_token);
        onClaimed?.();
      } else {
        const left = result.attempts_left ?? 0;
        setClaim({ ...claim, attempts_left: left });
        setProblem(left ? `That is not the answer. You have ${left} ${left === 1 ? "try" : "tries"} left.` : "You used all 3 tries. Please go to the campus desk.");
      }
    } catch (error) {
      setProblem(message(error));
    } finally {
      setBusy(false);
    }
  };

  if (code) {
    return (
      <div className="result-good" role="status" ref={pass}>
        <span className="stamp">Correct</span>
        <HandoverPass code={code} />
      </div>
    );
  }

  return (
    <div>
      <ul className="matches" data-count={matches.length}>
        {matches.map((m) => (
          <li key={m.found_item.id} data-chosen={chosen === m} data-faded={Boolean(chosen && chosen !== m)}>
            <Matchbox
              box={{ id: "", name: itemName(m.found_item), c: boxColor(m.found_item.id), r: "#1d1530" }}
              top={placeName(m.found_item.location_id)} photo={m.found_item.blurred_image_url} alt={m.found_item.description ?? "Found item"}
              inside={strength(m)} open
            />
            <p className="match-words">{m.found_item.description ? <q>{m.found_item.description}</q> : "The finder wrote nothing."}</p>
            <p className="hint">Found {niceDate(m.found_item.event_time)}</p>
            <button className="btn btn-small btn-sun" disabled={busy} onClick={() => start(m)}>This is mine</button>
          </li>
        ))}
      </ul>
      {chosen && (
        <div className="question-card">
          {claim && (
            <form onSubmit={check} className="form">
              <div className="field">
                <p className="small-print">The finder asks</p>
                <label htmlFor="answer" className="question-text">{claim.question}</label>
                <input id="answer" className="input" autoComplete="off" required autoFocus value={answer} onChange={(e) => setAnswer(e.target.value)} disabled={!claim.attempts_left} />
                <p className="hint">Capital letters and small words like &ldquo;a&rdquo; or &ldquo;the&rdquo; do not matter.</p>
              </div>
              <button className="btn btn-main" disabled={busy || !claim.attempts_left}>Check my answer</button>
            </form>
          )}
          {problem && <p className="error" role="alert">{problem}</p>}
        </div>
      )}
    </div>
  );
}
