"use client";

import { QRCodeSVG } from "qrcode.react";

/** The owner's pass. The finder scans it or types the code. */
export function HandoverPass({ code }: { code: string }) {
  const link = `${window.location.origin}/handover?code=${code}`;
  return (
    <div className="pass">
      <div className="pass-qr"><QRCodeSVG value={link} size={150} bgColor="#ffffff" fgColor="#1d1530" /></div>
      <div>
        <p className="small-print">Your handover code</p>
        <p className="pass-code">{code}</p>
        <p>Meet the finder on campus. Show this code only when you have the item in your hand.</p>
      </div>
    </div>
  );
}
