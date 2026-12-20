import Link from "next/link";

/** A match that has just been lit, inside a label. */
export function Mark() {
  return (
    <svg viewBox="0 0 64 64" aria-hidden="true">
      <rect x="2" y="2" width="60" height="60" rx="9" fill="#dd3b26" stroke="#1d1530" strokeWidth="3" />
      <g stroke="#f6b221" strokeWidth="4.2" strokeLinecap="round">
        <path d="M32 8v5M14.5 14.5l3.8 3.8M8 31h5M49.5 14.5l-3.8 3.8M56 31h-5" />
      </g>
      <path d="M29.4 34h5.2v23h-5.2z" fill="#fff3cf" stroke="#1d1530" strokeWidth="2.4" />
      <path d="M32 15c1.5 5.500 8.500 8 8.500 15.500A8.500 8.500 0 0 1 32 39a8.500 8.500 0 0 1-8.500-8.500C23.500 25 30 22.500 32 15Z" fill="#f6b221" stroke="#1d1530" strokeWidth="2.6" strokeLinejoin="round" />
      <path d="M32 27c.8 2.400 3.700 3.200 3.700 6a3.700 3.700 0 0 1-7.400 0c0-2.800 2.900-3.600 3.700-6Z" fill="#fff" />
    </svg>
  );
}

export function Logo() {
  return (
    <Link href="/" className="logo" aria-label="Prapti, home page">
      <Mark />
      <b>Prapti</b>
    </Link>
  );
}
