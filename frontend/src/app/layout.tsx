import type { Metadata, Viewport } from "next";
import { Anek_Devanagari, Anek_Latin, Shrikhand } from "next/font/google";

import { Footer } from "@/components/Footer";
import { Header } from "@/components/Header";

import "./globals.css";

// Three typefaces from Indian type designers
const display = Shrikhand({ weight: "400", subsets: ["latin"], variable: "--font-display" });
const body = Anek_Latin({ subsets: ["latin"], axes: ["wdth"], variable: "--font-body" });
const hindi = Anek_Devanagari({ weight: "800", subsets: ["devanagari"], variable: "--font-hindi", preload: false });

const description = "Lost something on the DSCE campus? Prapti compares it with every found item, by photo and by words, and proves who the owner is.";

export const metadata: Metadata = {
  title: { default: "Prapti, campus lost and found", template: "%s | Prapti" },
  description,
  openGraph: { title: "Prapti, campus lost and found", description, type: "website" },
};

export const viewport: Viewport = { themeColor: "#f6b221" };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`${display.variable} ${body.variable} ${hindi.variable}`}>
      <body>
        <a className="skip" href="#main">Skip to the page</a>
        <Header />
        <main id="main">{children}</main>
        <Footer />
      </body>
    </html>
  );
}
