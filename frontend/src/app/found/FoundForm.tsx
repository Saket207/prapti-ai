"use client";

import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";

import { PhotoPicker } from "@/components/PhotoPicker";
import { PlaceAndTime, localNow } from "@/components/PlaceAndTime";
import { Strike } from "@/components/ui/Strike";
import { api, type Item } from "@/lib/api";
import { IS_DEMO } from "@/lib/session";
import { itemName, message, placeName } from "@/lib/words";

export function FoundForm() {
  const [photo, setPhoto] = useState<File | null>(null);
  const [words, setWords] = useState("");
  const [place, setPlace] = useState("");
  const [time, setTime] = useState(localNow);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const [item, setItem] = useState<Item | null>(null);
  const top = useRef<HTMLDivElement>(null);

  useEffect(() => { if (busy || item) top.current?.scrollIntoView({ block: "start" }); }, [busy, item]);

  const send = async (event: FormEvent) => {
    event.preventDefault();
    if (!photo) return setProblem("Please add a photo of the item.");
    setBusy(true); setProblem("");
    const form = new FormData();
    form.append("photo", photo);
    if (words.trim()) form.append("description", words.trim());
    form.append("location_id", place);
    form.append("secret_question", question);
    form.append("secret_answer", answer);
    if (time) form.append("event_time", new Date(time).toISOString());
    try {
      setItem(await api.reportFound(form));
    } catch (error) {
      setProblem(message(error));
    } finally {
      setBusy(false);
    }
  };

  if (busy) return <div className="sheet waiting" ref={top}><Strike label="Hiding private details and saving" /></div>;

  if (item) {
    return (
      <div className="sheet saved" ref={top}>
        {item.blurred_image_url && <img src={item.blurred_image_url} alt="The safe photo that other people see" />}
        <div>
          <span className="stamp">Saved</span>
          <h2>{itemName(item)}</h2>
          <p>Found near: {placeName(item.location_id)}. This is the photo that other people see.</p>
          <p>We will send you an email when the owner gives the right answer. Please keep the item safe, or give it to the campus desk.{IS_DEMO && " (The demo sends no emails.)"}</p>
          <div className="sheet-foot">
            <Link href="/items" className="btn btn-small">Go to my reports</Link>
            <button className="text-btn" onClick={() => { setItem(null); setPhoto(null); setWords(""); setQuestion(""); setAnswer(""); }}>Report another item</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <form className="sheet form" onSubmit={send}>
      <PhotoPicker label="A photo of the item" hint="Put it on a plain table or floor. Faces and card text will be hidden." photo={photo} onPhoto={setPhoto} />
      <div className="field">
        <label htmlFor="words">A few words <span className="hint">(optional, but it helps a lot)</span></label>
        <input id="words" className="input" maxLength={600} value={words} onChange={(e) => setWords(e.target.value)} placeholder="Blue laptop bag with shoulder straps" />
      </div>
      <PlaceAndTime verb="found" place={place} time={time} onPlace={setPlace} onTime={setTime} />
      <fieldset className="secret">
        <legend className="label" style={{ float: "left", marginBottom: 4 }}>One question for the owner</legend>
        <p style={{ clear: "both" }}>Ask about something that the photo does not show. Only the real owner should know the answer.</p>
        <div className="two">
          <div className="field">
            <label htmlFor="question">Question</label>
            <input id="question" className="input" required minLength={3} maxLength={200} value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="What is tied to the zip?" />
          </div>
          <div className="field">
            <label htmlFor="secret-answer">Answer, in one or two words</label>
            <input id="secret-answer" className="input" required maxLength={200} value={answer} onChange={(e) => setAnswer(e.target.value)} placeholder="Red ribbon" autoComplete="off" />
          </div>
        </div>
      </fieldset>
      {problem && <p className="error" role="alert">{problem}</p>}
      <button className="btn btn-main">Report this item</button>
    </form>
  );
}
