import type { Metadata } from "next";

import { NeedSignIn } from "@/components/NeedSignIn";
import { LostForm } from "./LostForm";

export const metadata: Metadata = { title: "I lost something" };

export default function LostPage() {
  return (
    <div className="page page-sky">
      <div className="shell">
        <header className="page-head">
          <h1>What did you lose?</h1>
          <p>Tell us what it looks like. Prapti compares it with every open found item and shows up to three matches.</p>
        </header>
        <NeedSignIn><LostForm /></NeedSignIn>
      </div>
    </div>
  );
}
