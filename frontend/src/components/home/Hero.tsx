import Link from "next/link";
import type { CSSProperties } from "react";

import { Matchbox } from "@/components/ui/Matchbox";
import { BOXES } from "@/data/boxes";

/** [picture, place, what is in the tray] */
const WALL: [string, string, string][][] = [
  [["headphones", "Computing Hub", "Orange circles, long wire"], ["green-umbrella", "Main Gates", "Hook handle"], ["card-holder", "Canteen", "Three card slots"], ["orange-cap", "Parking", "Coral colour"]],
  [["umbrella", "Main Gates", "Opens with a button"], ["watch", "Gym", "Brown leather strap"], ["mouse", "MBA Block", "Side buttons"], ["red-backpack", "Auditorium", "Has a tassel"]],
  [["planner", "Biotech", "Pineapples on the cover"], ["backpack", "Central Library", "Two straps at the back"], ["wallet", "Heritage Block", "Butterfly on the front"], ["speaker", "Amphitheatre", "Still has some charge"]],
  [["bottle", "Gym", "Pink cover"], ["yellow-umbrella", "Parking", "Folds small"], ["notebook", "Design Studio", "Elastic band"], ["earbuds", "Computing Hub", "Both are in the case"]],
  [["cap", "Parking", "Adjustable"], ["black-backpack", "Library", "Small keychain"], ["power-bank", "Auditorium", "Half full"], ["glasses", "Electrical Block", "Green glass"]],
  [["pen", "Heritage Block", "Writes blue"], ["handbag", "Canteen", "Long handles"], ["headphones-flat", "Computing Hub", "Foldable"], ["watch-front", "Gym", "White dial"]],
];

export function Hero() {
  return (
    <section className="hero">
      <div className="wall" aria-hidden="true">
        {WALL.map((column, n) => (
          <div className="wall-col" key={n} style={{ "--s": `${62 + n * 7}s` } as CSSProperties}>
            {[...column, ...column].map(([id, place, note], i) => (
              <Matchbox key={i} box={BOXES[id]} top={place} inside={note} />
            ))}
          </div>
        ))}
      </div>
      <div className="hero-card">
        <p className="small-print">For Dayananda Sagar College of Engineering</p>
        <h1>Lost it on campus? Let&rsquo;s find its match.</h1>
        <p className="hero-text">
          Prapti compares your lost item with everything people have found, by photo and by words. Then it checks that the
          right person gets it back.
        </p>
        <div className="hero-actions">
          <Link href="/lost" className="btn btn-main">I lost something</Link>
          <Link href="/found" className="btn btn-sun">I found something</Link>
        </div>
      </div>
      <p className="hero-foot small-print">The boxes show sample items</p>
    </section>
  );
}
