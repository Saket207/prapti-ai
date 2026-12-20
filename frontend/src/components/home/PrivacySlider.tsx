"use client";

import Image from "next/image";
import { useState, type CSSProperties } from "react";

export function PrivacySlider() {
  const [cut, setCut] = useState(52);
  return (
    <section className="privacy">
      <div className="shell privacy-grid">
        <div>
          <h2>Your details stay private</h2>
          <p>
            Somebody finds your ID card and uploads a photo. Before anybody else sees it, Prapti looks for faces, text and
            barcodes, and hides them.
          </p>
          <ul className="ticks">
            <li>Other students see only the safe photo.</li>
            <li>The original is locked. Only the campus desk can open it, with a link that ends after 60 seconds.</li>
            <li>If the privacy step fails, the photo is not published.</li>
          </ul>
        </div>
        <div className="slider" style={{ "--cut": `${cut}%` } as CSSProperties}>
          <Image src="/privacy/after.webp" width={1280} height={848} alt="The same card after the privacy step. All text is hidden." />
          <div className="slider-top"><Image src="/privacy/before.webp" width={1280} height={848} alt="A sample ID card with readable text" /></div>
          <span className="slider-line" aria-hidden="true"><svg viewBox="0 0 40 20"><path d="m12 3-8 7 8 7M28 3l8 7-8 7" /></svg></span>
          <input type="range" min="0" max="100" value={cut} onChange={(e) => setCut(Number(e.target.value))} aria-label="Compare the original and the safe photo" />
          <span className="tag tag-left small-print">Finder&rsquo;s photo</span>
          <span className="tag tag-right small-print">What people see</span>
        </div>
      </div>
    </section>
  );
}
