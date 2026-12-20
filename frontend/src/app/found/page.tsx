import type { Metadata } from "next";

import { NeedSignIn } from "@/components/NeedSignIn";
import { FoundForm } from "./FoundForm";

export const metadata: Metadata = { title: "I found something" };

export default function FoundPage() {
  return (
    <div className="page page-sun">
      <div className="shell">
        <header className="page-head">
          <h1>Thank you for picking it up.</h1>
          <p>One photo and one question. Prapti hides private details and looks for the owner.</p>
        </header>
        <NeedSignIn><FoundForm /></NeedSignIn>
      </div>
    </div>
  );
}
