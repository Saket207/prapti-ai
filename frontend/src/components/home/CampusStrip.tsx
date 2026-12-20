import Link from "next/link";

const PHOTOS = [
  ["library-outside", "Library and Information Centre"],
  ["rainbow-wall", "The rainbow wall"],
  ["amphitheatre", "The green amphitheatre"],
  ["tower", "Colour and glass"],
  ["library-books", "Between the bookshelves"],
  ["automobile-block", "Automobile Engineering"],
  ["steps", "The stone steps"],
  ["glass-block", "The glass block"],
  ["rock-garden", "The way to the rock garden"],
  ["courts", "The sports courts"],
];

export function CampusStrip() {
  return (
    <section className="campus-strip">
      <div className="shell">
        <div className="section-head">
          <h2>One college, fourteen places to lose a pen</h2>
          <p>Prapti knows the campus. A bag found in the library fits better with a bag that was lost in the library.</p>
        </div>
      </div>
      <div className="strip">
        {[0, 1].map((copy) => (
          <div className="strip-row" key={copy} aria-hidden={copy === 1}>
            {PHOTOS.map(([file, caption]) => (
              <figure key={file}>
                <img src={`/campus/${file}.webp`} alt={copy ? "" : caption} loading="lazy" />
                <figcaption className="small-print">{caption}</figcaption>
              </figure>
            ))}
          </div>
        ))}
      </div>
      <div className="shell"><Link href="/campus" className="btn">See all fourteen places</Link></div>
    </section>
  );
}
