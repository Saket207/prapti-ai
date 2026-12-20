import type { Metadata } from "next";
import Image from "next/image";

import { PLACES, placeName } from "@/lib/words";

export const metadata: Metadata = { title: "Places on campus", description: "The fourteen places on the DSCE campus that Prapti knows." };

/** Only places where we are sure what the photo shows */
const PHOTO: Record<string, [string, number, number, string]> = {
  block_2_library: ["library-outside", 909, 500, "The library from the outside"],
  blocks_3_4_aero_auto: ["automobile-block", 1217, 748, "The Automobile Engineering building"],
  pc_sagar_auditorium: ["amphitheatre", 1297, 771, "The green amphitheatre"],
  indoor_gym_sports: ["courts", 1280, 960, "The sports courts"],
};
const COLORS = ["#f6b221", "#9fd0e6", "#f4a6b0", "#fffdf7"];

export default function CampusPage() {
  return (
    <div className="campus-page">
      <header className="campus-hero">
        <img src="/campus/amphitheatre.webp" alt="The green amphitheatre at DSCE" />
        <div className="shell">
          <div className="campus-title">
            <h1>The campus, place by place</h1>
            <p>
              Dayananda Sagar College of Engineering is an autonomous institute in Kumaraswamy Layout, Bengaluru. It is
              affiliated to VTU and accredited by NAAC with an &lsquo;A&rsquo; grade.
            </p>
          </div>
        </div>
      </header>

      <div className="shell">
        <p className="campus-intro">
          When you report an item, you choose one of these fourteen places. Two reports from the same place, or from two
          places that are near each other, fit together better.
        </p>
        <ul className="place-grid">
          {PLACES.map((p, n) => {
            const photo = PHOTO[p.id];
            return (
              <li key={p.id} className={photo ? "place has-photo" : "place"} style={{ background: COLORS[n % COLORS.length] }}>
                {photo && <Image src={`/campus/${photo[0]}.webp`} width={photo[1]} height={photo[2]} alt={photo[3]} sizes="(max-width: 720px) 100vw, 600px" />}
                <div>
                  <p className="small-print">{p.sector}</p>
                  <h2>{placeName(p.id)}</h2>
                  <p>{p.departments.join(", ")}</p>
                </div>
              </li>
            );
          })}
        </ul>

        <section className="gallery" aria-label="Campus photos">
          <h2>Look around</h2>
          <div className="gallery-grid">
            {[["rainbow-wall", "The rainbow wall. Its colours are the colours of this website.", 825, 1100], ["library-books", "Bookshelves in the library", 1800, 799], ["tower", "Colour and glass", 824, 1100], ["library-hall", "The reading hall", 1800, 799], ["steps", "The stone steps", 733, 1100], ["colour-blocks", "Coloured windows", 1600, 1071], ["flowers", "The fountain in front of the glass wall", 561, 1000], ["palms", "Palm trees and clouds", 1280, 1026]].map(([file, caption, w, h]) => (
              <figure key={file} style={{ flexGrow: Number(w) / Number(h), flexBasis: `${(Number(w) / Number(h)) * 290}px` }}>
                <Image src={`/campus/${file}.webp`} width={Number(w)} height={Number(h)} alt={String(caption)} sizes="(max-width: 720px) 100vw, 50vw" />
                <figcaption>{caption}</figcaption>
              </figure>
            ))}
          </div>
        </section>

        <section id="credits" className="credits">
          <h2>Credits</h2>
          <ul>
            <li>Campus and library photos: <a href="https://www.dsce.edu.in">dsce.edu.in</a>, the website of the college.</li>
            <li>Automobile Engineering and amphitheatre: AjZock on <a href="https://commons.wikimedia.org/wiki/Category:Dayananda_Sagar_Institutions">Wikimedia Commons</a>, CC0.</li>
            <li>Coloured windows: DSCAblr on Wikimedia Commons, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. We made the photo smaller.</li>
            <li>Item pictures: <a href="https://amazon-berkeley-objects.s3.amazonaws.com/index.html">Amazon Berkeley Objects</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. We cut out the background.</li>
            <li>Typefaces: Shrikhand by Jonny Pinhorn, and Anek by Ek Type, both under the Open Font License.</li>
          </ul>
        </section>
      </div>
    </div>
  );
}
