"use client";

/**
 * Who is using the website?
 * Demo mode: one of three sample people. Real mode: a Supabase account (email and password).
 */

import { useSyncExternalStore } from "react";

const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL?.replace(/\/$/, "");
const SUPABASE_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

export const IS_DEMO = !SUPABASE_URL || !SUPABASE_KEY;

export interface Session {
  token: string;
  name: string;
  refresh?: string;
  expiresAt?: number;
}

export const DEMO_PEOPLE = [
  { token: "demo-owner", name: "Ananya", role: "Lost something", text: "Report a lost item, see matches and prove that it is yours." },
  { token: "demo-finder", name: "Rahul", role: "Found something", text: "Report a found item and confirm the handover with a code." },
  { token: "demo-desk", name: "Campus desk", role: "Sees everything", text: "All reports, the numbers, and original photos for a dispute." },
];

const KEY = IS_DEMO ? "prapti-demo-person" : "prapti-session";
const DEMO_DEFAULT: Session = { token: DEMO_PEOPLE[0].token, name: DEMO_PEOPLE[0].name };
const listeners = new Set<() => void>();
let cache: { raw: string | null; value: Session | null } | undefined;

function read(): Session | null {
  const raw = localStorage.getItem(KEY);
  if (!cache || cache.raw !== raw) {
    let value: Session | null = null;
    try {
      value = raw ? (JSON.parse(raw) as Session) : null;
    } catch {
      value = null;
    }
    cache = { raw, value: value ?? (IS_DEMO ? DEMO_DEFAULT : null) };
  }
  return cache.value;
}

function save(session: Session | null) {
  if (session) localStorage.setItem(KEY, JSON.stringify(session));
  else localStorage.removeItem(KEY);
  listeners.forEach((tell) => tell());
}

function subscribe(tell: () => void) {
  listeners.add(tell);
  window.addEventListener("storage", tell);
  return () => {
    listeners.delete(tell);
    window.removeEventListener("storage", tell);
  };
}

/** undefined while the page loads, null when nobody is signed in */
export function useSession(): Session | null | undefined {
  return useSyncExternalStore(subscribe, read, () => undefined);
}

export function chooseDemoPerson(token: string) {
  const person = DEMO_PEOPLE.find((p) => p.token === token);
  if (person) save({ token: person.token, name: person.name });
}

export const signOut = () => save(null);

interface AuthAnswer {
  access_token?: string;
  refresh_token?: string;
  expires_in?: number;
  user?: { email?: string; user_metadata?: { full_name?: string } };
  msg?: string;
  error_description?: string;
}

async function auth(path: string, body: object): Promise<AuthAnswer> {
  const answer = await fetch(`${SUPABASE_URL}/auth/v1/${path}`, {
    method: "POST",
    headers: { apikey: SUPABASE_KEY!, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data: AuthAnswer = await answer.json().catch(() => ({}));
  if (!answer.ok) throw new Error(data.msg || data.error_description || "We could not sign you in. Please try again.");
  return data;
}

function keep(data: AuthAnswer, name?: string) {
  if (!data.access_token) return false;
  save({
    token: data.access_token,
    refresh: data.refresh_token,
    expiresAt: Date.now() + (data.expires_in ?? 3600) * 1000,
    name: name || data.user?.user_metadata?.full_name || data.user?.email?.split("@")[0] || "You",
  });
  return true;
}

export async function signIn(email: string, password: string) {
  keep(await auth("token?grant_type=password", { email, password }));
}

/** Returns false when the person must first open the link in the email. */
export async function signUp(name: string, email: string, password: string) {
  return keep(await auth("signup", { email, password, data: { full_name: name } }), name);
}

/** The token for the next request. A token that ends soon is renewed first. */
export async function currentToken(): Promise<string | null> {
  const session = read();
  if (!session) return null;
  if (session.refresh && session.expiresAt && session.expiresAt - Date.now() < 60_000) {
    try {
      keep(await auth("token?grant_type=refresh_token", { refresh_token: session.refresh }), session.name);
    } catch {
      save(null);
    }
    return read()?.token ?? null;
  }
  return session.token;
}
