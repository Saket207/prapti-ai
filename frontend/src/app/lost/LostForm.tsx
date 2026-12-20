"use client";

import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";

import { MatchList } from "@/components/MatchList";
import { PhotoPicker } from "@/components/PhotoPicker";
import { PlaceAndTime, localNow } from "@/components/PlaceAndTime";
import { Strike } from "@/components/ui/Strike";
import { api, type Item, type Match } from "@/lib/api";
import { IS_DEMO } from "@/lib/session";
import { itemName, message } from "@/lib/words";

export function LostForm() {
  const [photo, setPhoto] = useState<File | null>(null);
  const [words, setWords] = useState("");
  const [place, setPlace] = useState("");
  const [time, setTime] = useState(localNow);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const [result, setResult] = useState<{ item: Item; matches: Match[] } | null>(null);
  const top = useRef<HTMLDivElement>(null);

  useEffect(() => { if (busy || result) top.current?.scrollIntoView({ block: "start" }); }, [busy, result]);

  const send = async (event: FormEvent) => {
    event.preventDefault();
    if (!photo && !words.trim()) return setProblem("Please add a photo or write a few words.");
    setBusy(true); setProblem("");
    const form = new FormData();
    if (photo) form.append("photo", photo);
    if (words.trim()) form.append("description", words.trim());
    form.append("location_id", place);
    if (time) form.append("event_time", new Date(time).toISOString());
    try {
      setResult(await api.reportLost(form));
    } catch (error) {
      setProblem(message(error));
    } finally {
      setBusy(false);
    }
  };

  if (busy) return <div className="sheet waiting" ref={top}><Strike label="Looking through all found items" /></div>;

  if (result) {
    const count = result.matches.length;
    return (
      <div className="sheet" ref={top}>
        <div className="sheet-head">
          <h2>{count ? (count === 1 ? "We found one match" : `We found ${count} possible matches`) : "No match yet"}</h2>
          <p>
            Prapti read your report as: <b>{itemName(result.item)}</b>.{" "}
            {count ? `${count === 1 ? "Is it" : "Is one of them"} yours? Prove it with one answer.` : "Your report stays open. We will send you an email when somebody reports an item that fits."}{!count && IS_DEMO && " (The demo sends no emails.)"}
          </p>
        </div>
        {count > 0 && <MatchList lostId={result.item.id} matches={result.matches} />}
        <div className="sheet-foot">
          <Link href="/items" className="btn btn-small">Go to my reports</Link>
          <button className="text-btn" onClick={() => { setResult(null); setPhoto(null); setWords(""); }}>Report another item</button>
        </div>
      </div>
    );
  }

  return (
    <form className="sheet form" onSubmit={send}>
      <PhotoPicker label="A photo of your item" hint="An old photo is fine. No photo? Then write a few words." photo={photo} onPhoto={setPhoto} />
      <div className="field">
        <label htmlFor="words">What does it look like?</label>
        <textarea id="words" className="input" maxLength={600} value={words} onChange={(e) => setWords(e.target.value)} placeholder="Blue backpack with a laptop pocket" aria-describedby="words-hint" />
        <p className="hint" id="words-hint">Type, colour, and one special detail. Do not write private things like a card number.</p>
      </div>
      <PlaceAndTime verb="lost" place={place} time={time} onPlace={setPlace} onTime={setTime} />
      {problem && <p className="error" role="alert">{problem}</p>}
      <button className="btn btn-main">Find my item</button>
    </form>
  );
}
