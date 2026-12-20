/** A burning match. Shown while the model is working. */
export function Strike({ label }: { label: string }) {
  return (
    <div role="status" style={{ textAlign: "center" }}>
      <div className="strike">
        <svg viewBox="0 0 64 64" aria-hidden="true">
          <path d="M29.500 34h5v28h-5z" fill="#ecd9ac" stroke="#1d1530" strokeWidth="2" />
          <path className="flame" d="M32 4c2 8 12 12 12 22a12 12 0 0 1-24 0C20 17 30 13 32 4Z" fill="#f6b221" stroke="#1d1530" strokeWidth="2.400" strokeLinejoin="round" />
          <path className="flame" d="M32 18c1 4 6 5 6 10a6 6 0 0 1-12 0c0-5 5-6 6-10Z" fill="#dd3b26" />
        </svg>
      </div>
      <p><b>{label}</b></p>
    </div>
  );
}
