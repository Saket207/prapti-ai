import type { Metadata } from "next";

import { NeedSignIn } from "@/components/NeedSignIn";
import { Desk } from "./Desk";

export const metadata: Metadata = { title: "Campus desk", robots: { index: false } };

export default function AdminPage() {
  return (
    <div className="page page-sky">
      <div className="shell">
        <header className="page-head">
          <h1>Campus desk</h1>
          <p>Every report on campus in one place.</p>
        </header>
        <NeedSignIn><Desk /></NeedSignIn>
      </div>
    </div>
  );
}
