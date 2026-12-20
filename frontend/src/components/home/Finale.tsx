import Link from "next/link";

const THINGS = ["umbrella", "headphones", "bottle", "red-backpack", "watch-front", "cap"];

export function Finale() {
  return (
    <section className="finale">
      <div className="finale-things" aria-hidden="true">
        {THINGS.map((t) => <img key={t} src={`/items/${t}.webp`} alt="" loading="lazy" />)}
      </div>
      <div className="shell">
        <h2>Somebody may have found it already.</h2>
        <div className="hero-actions">
          <Link href="/lost" className="btn btn-sun">I lost something</Link>
          <Link href="/found" className="btn">I found something</Link>
        </div>
      </div>
    </section>
  );
}
