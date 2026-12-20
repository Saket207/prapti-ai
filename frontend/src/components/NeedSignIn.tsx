"use client";

import Link from "next/link";
import type { ReactNode } from "react";

import { useSession } from "@/lib/session";

/** Shows the page only to a person who is signed in. A new person starts with a fresh page. */
export function NeedSignIn({ children }: { children: ReactNode }) {
  const session = useSession();
  if (session === undefined) return <div style={{ minHeight: "60vh" }} />;
  if (session === null) {
    return (
      <div className="sheet sign-first">
        <h2>Please sign in first</h2>
        <p>Prapti needs to know who reports an item, so that it can send you an email when there is news.</p>
        <Link href="/login" className="btn btn-main">Sign in or create an account</Link>
      </div>
    );
  }
  return <div key={session.name}>{children}</div>;
}
