"use client";

import { useEffect, useRef, useState } from "react";

/** One sample story in five scenes. The backpack travels through them while you scroll. */
const SCENES = [
  { time: "4:10 pm", place: "Central Library", photo: "library-tables", title: "A bag stays behind", text: "Ananya runs to catch her bus. Her blue backpack stays in the library." },
  { time: "5:25 pm", place: "Central Library", photo: "library-books", title: "Rahul takes one photo", text: "He finds the bag near the shelves and reports it. He also writes a question that only the owner can answer." },
  { time: "8:40 pm", place: "At home", photo: null, title: "Two photos, one match", text: "Ananya uploads an old photo of her bag. Her photo shows the front, his photo shows the back. Prapti still puts them together." },
  { time: "8:42 pm", place: "One question", photo: "library-lounge", title: "Only the owner knows", text: "“What is tied to the zip?” She has three tries. She needs one." },
  { time: "Next morning", place: "Amphitheatre", photo: "amphitheatre", title: "Back home", text: "They meet on campus. Ananya shows her code, Rahul types it in, and the report is closed." },
];

/** Where the backpack is in each scene: x and y in % of the stage, size, turn */
const PATH = [
  { x: 64, y: 62, s: 1, r: -7 },
  { x: 60, y: 54, s: 0.92, r: 5 },
  { x: 49, y: 47, s: 0.84, r: -3 },
  { x: 76, y: 60, s: 0.85, r: 4 },
  { x: 64, y: 57, s: 1.05, r: 0 },
];
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const soft = (t: number) => t * t * (3 - 2 * t);

export function Story() {
  const root = useRef<HTMLElement>(null);
  const bag = useRef<HTMLDivElement>(null);
  const [scene, setScene] = useState(0);

  useEffect(() => {
    let frame = 0;
    const update = () => {
      frame = 0;
      const box = root.current!.getBoundingClientRect();
      const p = Math.min(0.9999, Math.max(0, -box.top / (box.height - innerHeight))) * SCENES.length;
      const n = Math.floor(p);
      setScene(n);
      const narrow = innerWidth < 800;
      const place = (i: number) => (narrow ? { x: i === 2 ? 27 : 50, y: 36, s: i === 2 ? 0.72 : 1, r: PATH[i].r } : PATH[i]);
      const a = place(n), b = place(Math.min(n + 1, PATH.length - 1));
      const t = soft(Math.max(0, (p - n - 0.62) / 0.38)); // the bag rests first, then it moves
      const x = (mix(a.x, b.x, t) / 100) * innerWidth, y = (mix(a.y, b.y, t) / 100) * innerHeight;
      bag.current!.style.transform = `translate(${x}px, ${y}px) translate(-50%, -50%) rotate(${mix(a.r, b.r, t)}deg) scale(${mix(a.s, b.s, t)})`;
    };
    const ask = () => { if (!frame) frame = requestAnimationFrame(update); };
    update();
    addEventListener("scroll", ask, { passive: true });
    addEventListener("resize", ask);
    return () => { cancelAnimationFrame(frame); removeEventListener("scroll", ask); removeEventListener("resize", ask); };
  }, []);

  const go = (n: number) => {
    const top = root.current!.getBoundingClientRect().top + scrollY;
    const step = (root.current!.offsetHeight - innerHeight) / SCENES.length;
    scrollTo({ top: top + step * (n + 0.3) });
  };

  return (
    <section className="story" ref={root} aria-label="A sample story in five scenes">
      <div className="stage" data-scene={scene}>
        {SCENES.map((s, n) => (
          <div key={s.title} className="scene-bg" data-on={n === scene} aria-hidden="true">
            {s.photo && <img src={`/campus/${s.photo}.webp`} alt="" loading={n ? "lazy" : "eager"} />}
          </div>
        ))}

        <div className="bag" ref={bag} aria-hidden="true"><img src="/items/backpack.webp" alt="" /></div>

        <div className="prop finder-view" data-on={scene === 1} aria-hidden="true"><i /><i /><i /><i /><b className="small-print">Photo taken</b></div>
        <div className="prop twin" data-on={scene === 2} aria-hidden="true">
          <img src="/items/backpack-back.webp" alt="" />
          <ul><li>Photos agree</li><li>Words agree</li><li>Same place</li><li>Same day</li></ul>
        </div>
        <div className="prop ask" data-on={scene === 3} aria-hidden="true">
          <p>What is tied to the zip?</p>
          <p className="typed">Red ribbon</p>
          <span className="stamp">Correct</span>
        </div>
        <div className="prop done" data-on={scene === 4} aria-hidden="true"><span className="stamp">Returned</span></div>

        <div className="scene-card">
          {SCENES.map((s, n) => (
            <div key={s.title} className="scene-text" data-on={n === scene}>
              <p className="small-print">{s.time}, {s.place}</p>
              <h2>{s.title}</h2>
              <p>{s.text}</p>
            </div>
          ))}
          <div className="dots">
            {SCENES.map((s, n) => (
              <button key={s.title} aria-label={`Scene ${n + 1}: ${s.title}`} aria-current={n === scene} onClick={() => go(n)} />
            ))}
          </div>
        </div>
        <p className="stage-note small-print">A sample story with invented people</p>
      </div>
    </section>
  );
}
