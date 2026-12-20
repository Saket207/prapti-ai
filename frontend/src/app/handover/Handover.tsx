"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useState, type FormEvent } from "react";

import { api } from "@/lib/api";
import { message, typeName } from "@/lib/words";

const tidy = (text: string) => {
  const letters = text.toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 8);
  return letters.length > 4 ? `${letters.slice(0, 4)}-${letters.slice(4)}` : letters;
};

export function Handover() {
  const [code, setCode] = useState(tidy(useSearchParams().get("code") ?? ""));
  const [problem, setProblem] = useState("");
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState<string | null>(null);

  const confirm = async (event: FormEvent) => {
    event.preventDefault();
    setBusy(true); setProblem("");
    try {
      setDone(typeName((await api.confirmHandover(code)).category));
    } catch (error) {
      setProblem(message(error));
    } finally {
      setBusy(false);
    }
  };

  if (done) {
    return (
      <div className="sheet sign-first" role="status">
        <span className="stamp">Returned</span>
        <h2>{done}: back home.</h2>
        <p>Thank you for helping. Both reports are closed now.</p>
        <Link href="/items" className="btn btn-small">Go to my reports</Link>
      </div>
    );
  }
  return (
    <form className="sheet form handover" onSubmit={confirm}>
      <div className="field">
        <label htmlFor="code">The owner&rsquo;s code</label>
        <input id="code" className="input code-input" required minLength={9} placeholder="ABCD-2345" autoComplete="off" spellCheck={false} value={code} onChange={(e) => setCode(tidy(e.target.value))} />
        <p className="hint">Eight letters and numbers. You can also scan the owner&rsquo;s QR code with your phone camera.</p>
      </div>
      {problem && <p className="error" role="alert">{problem}</p>}
      <button className="btn btn-main" disabled={busy}>The item is back with its owner</button>
    </form>
  );
}
