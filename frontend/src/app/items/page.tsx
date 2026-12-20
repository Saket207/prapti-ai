import type { Metadata } from "next";

import { NeedSignIn } from "@/components/NeedSignIn";
import { Reports } from "./Reports";

export const metadata: Metadata = { title: "My reports" };

export default function ItemsPage() {
  return (
    <div className="page page-rose">
      <div className="shell">
        <header className="page-head">
          <h1>My reports</h1>
          <p>Everything you lost or found, and the next step for each item.</p>
        </header>
        <NeedSignIn><Reports /></NeedSignIn>
      </div>
    </div>
  );
}
