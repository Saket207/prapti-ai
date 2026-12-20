import type { Metadata } from "next";
import { Suspense } from "react";

import { NeedSignIn } from "@/components/NeedSignIn";
import { Handover } from "./Handover";

export const metadata: Metadata = { title: "Confirm a handover" };

export default function HandoverPage() {
  return (
    <div className="page page-sun">
      <div className="shell">
        <header className="page-head">
          <h1>Give it back</h1>
          <p>You found an item and you meet the owner now. Ask for the code, then type it here.</p>
        </header>
        <Suspense><NeedSignIn><Handover /></NeedSignIn></Suspense>
      </div>
    </div>
  );
}
