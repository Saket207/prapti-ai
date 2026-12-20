import type { Metadata } from "next";
import Link from "next/link";

import results from "@/data/results.json";

export const metadata: Metadata = { title: "How it works", description: "How Prapti matches items, hides private details and checks the owner. With honest test results." };

const STEPS = [
  ["backpack", "Report", "You lost something: add an old photo, a few words, the place and the time. You found something: take one photo and write one question for the owner."],
  ["glasses", "Hide", "Prapti looks for faces, text and barcodes. It hides them before the photo becomes public. The original photo stays locked."],
  ["headphones", "Match", "A vision model turns each photo and each text into 512 numbers. Things that look alike get similar numbers, so Prapti can compare a photo with a photo, and also a photo with words."],
  ["umbrella", "Prove", "The owner answers the finder’s question. There are three tries for each item. The finder’s answer is never sent to another person’s browser."],
  ["watch-front", "Meet", "The owner gets a code. The finder types it in or scans it when they meet. Then both reports are closed."],
];

const ROWS = [
  ["Photo and words, right item first", results.old.first, results.new.first],
  ["Photo and words, right item in the top three", results.old.top3, results.new.top3],
  ["Only words, right item first", results.old.words, results.new.words],
  ["Item type from a photo (bag, watch, bottle)", results.old.type, results.new.type],
] as const;

export default function HowItWorks() {
  return (
    <>
      <div className="page page-sky">
        <div className="shell">
          <header className="page-head">
            <h1>From lost to found in five steps</h1>
            <p>What Prapti does with your report, and how well it does it.</p>
          </header>
          <ol className="steps">
            {STEPS.map(([picture, title, text]) => (
              <li key={title}>
                <img src={`/items/${picture}.webp`} alt="" />
                <div><h2>{title}</h2><p>{text}</p></div>
              </li>
            ))}
          </ol>
        </div>
      </div>

      <section id="test" className="test">
        <div className="shell">
          <div className="section-head">
            <h2>How good is it?</h2>
            <p>
              We took {results.items} real products. Each one has two different photos: one for the owner and one for the
              finder. We also wrote words for both sides. Then Prapti compared every lost item with all {results.items} found items.
            </p>
          </div>
          <table className="results">
            <thead><tr><th scope="col">Test</th><th scope="col">First version</th><th scope="col">Prapti today</th></tr></thead>
            <tbody>
              {ROWS.map(([name, before, now]) => (
                <tr key={name}>
                  <th scope="row">{name}</th>
                  <td><span className="result-bar" style={{ width: `${before * 0.7}%` }} />{before}%</td>
                  <td><span className="result-bar is-new" style={{ width: `${now * 0.7}%` }} />{now}%</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="limits">
            <div>
              <h3>What this test can&rsquo;t tell us</h3>
              <ul className="ticks">
                <li>The pictures are product photos, and we made the finder&rsquo;s backgrounds. Real phone photos are harder.</li>
                <li>We wrote the words ourselves. Students will write in other ways.</li>
                <li>{results.items} items is a small test. Place and time are not part of it.</li>
              </ul>
            </div>
            <div>
              <h3>When your item is not there</h3>
              <p>
                In our test, Prapti still showed something in about 8 of 10 cases, because another item looked alike. That is
                why a match is only a suggestion, and the owner must always answer the question.
              </p>
              <p style={{ marginTop: 14 }}>An email goes out only for a very strong match.</p>
            </div>
          </div>
          <p>The test, the photos and all results are in the <a href="https://github.com/Saket207/prapti-ai/tree/main/evaluation">evaluation folder on GitHub</a>.</p>
        </div>
      </section>

      <section className="under">
        <div className="shell">
          <div className="section-head"><h2>Under the hood</h2></div>
          <dl className="tech">
            <div><dt>Matching</dt><dd>CLIP ViT-B/32, trained by LAION on two billion pictures. A small model on top learns how much to trust photos and words.</dd></div>
            <div><dt>Privacy</dt><dd>YuNet finds faces and PP-OCR finds text. Both run on our own server. No photo goes to another AI company.</dd></div>
            <div><dt>Server</dt><dd>FastAPI in Python. The owner&rsquo;s answer is checked there, never in the browser.</dd></div>
            <div><dt>Data</dt><dd>Supabase with row level security. Original photos are in a private folder.</dd></div>
            <div><dt>Email</dt><dd>Brevo sends four kinds of message: a match, a claim, a code and a return.</dd></div>
            <div><dt>Website</dt><dd>Next.js and React, with our own design in plain CSS.</dd></div>
          </dl>
          <div className="hero-actions" style={{ justifyContent: "flex-start" }}>
            <Link href="/lost" className="btn btn-main">I lost something</Link>
            <a href="https://github.com/Saket207/prapti-ai" className="btn">Read the code</a>
          </div>
        </div>
      </section>
    </>
  );
}
