"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

import { Logo } from "@/components/ui/Logo";
import { DEMO_PEOPLE, IS_DEMO, chooseDemoPerson, signOut, useSession } from "@/lib/session";

const LINKS = [
  ["/lost", "I lost something"],
  ["/found", "I found something"],
  ["/items", "My reports"],
  ["/how-it-works", "How it works"],
  ["/campus", "Campus"],
  ["/admin", "Campus desk"],
];

function Who() {
  const session = useSession();
  if (session === undefined) return <div className="who" style={{ minWidth: 130 }} />;
  if (IS_DEMO) {
    return (
      <label className="who">
        <span>Demo, you are</span>
        <select aria-label="Choose a demo person" value={session?.token} onChange={(e) => chooseDemoPerson(e.target.value)}>
          {DEMO_PEOPLE.map((p) => <option key={p.token} value={p.token}>{p.name}</option>)}
        </select>
      </label>
    );
  }
  return session
    ? <div className="who"><span>{session.name}</span><button className="text-btn" onClick={signOut}>Sign out</button></div>
    : <div className="who"><Link className="btn btn-sun btn-small" href="/login">Sign in</Link></div>;
}

export function Header() {
  const path = usePathname();
  const [open, setOpen] = useState(false);
  return (
    <header className="top">
      <div className="shell top-row">
        <Logo />
        <nav className="nav" id="menu" data-open={open} aria-label="Main">
          {LINKS.map(([href, text]) => (
            <Link key={href} href={href} aria-current={path === href ? "page" : undefined} onClick={() => setOpen(false)}>{text}</Link>
          ))}
        </nav>
        <Who />
        <button className="btn btn-small menu-btn" aria-expanded={open} aria-controls="menu" onClick={() => setOpen(!open)}>{open ? "Close" : "Menu"}</button>
      </div>
    </header>
  );
}
