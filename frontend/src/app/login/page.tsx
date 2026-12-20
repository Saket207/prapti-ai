import type { Metadata } from "next";

import { Login } from "./Login";

export const metadata: Metadata = { title: "Sign in" };

export default function LoginPage() {
  return <div className="page page-sky"><div className="shell"><Login /></div></div>;
}
