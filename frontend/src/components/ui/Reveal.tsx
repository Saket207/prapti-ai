"use client";

import { useEffect, useRef, type CSSProperties, type ReactNode } from "react";

/** Moves its content in, once, when it comes on the screen. */
export function Reveal({ children, delay = 0, className = "" }: { children: ReactNode; delay?: number; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const node = ref.current!;
    const watcher = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      node.classList.add("is-in");
      watcher.disconnect();
    }, { rootMargin: "0px 0px -12% 0px" });
    watcher.observe(node);
    return () => watcher.disconnect();
  }, []);
  return <div ref={ref} className={`reveal ${className}`} style={{ "--d": `${delay}s` } as CSSProperties}>{children}</div>;
}
