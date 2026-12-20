"use client";

import { useEffect, useState } from "react";

const TYPES = ["image/jpeg", "image/png", "image/webp"];
const MAX = 5 * 1024 * 1024;

interface Props {
  label: string;
  hint: string;
  photo: File | null;
  onPhoto: (photo: File | null) => void;
}

export function PhotoPicker({ label, hint, photo, onPhoto }: Props) {
  const [over, setOver] = useState(false);
  const [problem, setProblem] = useState("");
  const [preview, setPreview] = useState("");

  useEffect(() => () => URL.revokeObjectURL(preview), [preview]);

  const take = (file?: File) => {
    if (!file) return;
    if (!TYPES.includes(file.type)) return setProblem("Please use a JPG, PNG or WebP photo.");
    if (file.size > MAX) return setProblem("This photo is larger than 5 MB.");
    setProblem("");
    setPreview(URL.createObjectURL(file));
    onPhoto(file);
  };

  return (
    <div className="field">
      <label htmlFor="photo">{label}</label>
      <div className="drop" data-over={over} onDragOver={(e) => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)} onDrop={(e) => { e.preventDefault(); setOver(false); take(e.dataTransfer.files[0]); }}>
        {photo && preview ? (
          <img src={preview} alt="Your photo" />
        ) : (
          <div>
            <svg viewBox="0 0 48 48" fill="none" stroke="#1d1530" strokeWidth="3" strokeLinejoin="round" aria-hidden="true">
              <path d="M5 14h9l4-6h12l4 6h9v26H5z" fill="#f6b221" /><circle cx="24" cy="26" r="8" fill="#fffdf7" />
            </svg>
            <b>Choose a photo</b>
            <span className="hint">or drop it here. JPG, PNG or WebP, up to 5 MB</span>
          </div>
        )}
        <input id="photo" type="file" accept={TYPES.join(",")} aria-describedby="photo-hint" onChange={(e) => take(e.target.files?.[0])} />
      </div>
      <p className="hint" id="photo-hint">{photo ? "Click the photo to change it." : hint}</p>
      {problem && <p className="error" role="alert">{problem}</p>}
    </div>
  );
}
