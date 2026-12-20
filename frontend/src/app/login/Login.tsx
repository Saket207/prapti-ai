"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { DEMO_PEOPLE, IS_DEMO, chooseDemoPerson, signIn, signUp } from "@/lib/session";
import { message } from "@/lib/words";

function DemoPeople() {
  const router = useRouter();
  return (
    <>
      <header className="page-head">
        <h1>Try Prapti as one of these people</h1>
        <p>This is the demo. You need no account, the people are invented, and the items are samples.</p>
      </header>
      <ul className="people">
        {DEMO_PEOPLE.map((p) => (
          <li key={p.token} className="sheet">
            <p className="small-print">{p.role}</p>
            <h2>{p.name}</h2>
            <p>{p.text}</p>
            <button className="btn btn-small btn-sun" onClick={() => { chooseDemoPerson(p.token); router.push(p.token === "demo-desk" ? "/admin" : p.token === "demo-finder" ? "/found" : "/lost"); }}>Continue as {p.name}</button>
          </li>
        ))}
      </ul>
    </>
  );
}

export function Login() {
  const router = useRouter();
  const [isNew, setIsNew] = useState(false);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const [checkMail, setCheckMail] = useState(false);

  if (IS_DEMO) return <DemoPeople />;

  const send = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const text = (name: string) => String(data.get(name) ?? "").trim();
    setBusy(true); setProblem("");
    try {
      if (!isNew) await signIn(text("email"), String(data.get("password")));
      else if (!(await signUp(text("name"), text("email"), String(data.get("password"))))) return setCheckMail(true);
      router.push("/items");
    } catch (error) {
      setProblem(message(error));
    } finally {
      setBusy(false);
    }
  };

  if (checkMail) return <div className="sheet sign-first"><h2>Check your email</h2><p>We sent you a link. Open it, then come back and sign in.</p><button className="btn btn-small" onClick={() => { setCheckMail(false); setIsNew(false); }}>Sign in</button></div>;

  return (
    <>
      <header className="page-head"><h1>{isNew ? "Create an account" : "Welcome back"}</h1></header>
      <form className="sheet form handover" onSubmit={send}>
        {isNew && <div className="field"><label htmlFor="name">Your name</label><input id="name" name="name" className="input" required maxLength={80} autoComplete="name" /></div>}
        <div className="field"><label htmlFor="email">Email</label><input id="email" name="email" type="email" className="input" required autoComplete="email" /></div>
        <div className="field"><label htmlFor="password">Password</label><input id="password" name="password" type="password" className="input" required minLength={8} autoComplete={isNew ? "new-password" : "current-password"} />{isNew && <p className="hint">At least 8 characters.</p>}</div>
        {problem && <p className="error" role="alert">{problem}</p>}
        <button className="btn btn-main" disabled={busy}>{isNew ? "Create my account" : "Sign in"}</button>
        <button type="button" className="text-btn" onClick={() => { setIsNew(!isNew); setProblem(""); }}>{isNew ? "I already have an account" : "I am new here"}</button>
      </form>
    </>
  );
}
