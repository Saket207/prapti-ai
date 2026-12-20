import Link from "next/link";

import { Logo } from "@/components/ui/Logo";

export function Footer() {
  return (
    <footer className="foot">
      <div className="shell">
        <div className="foot-grid">
          <div>
            <Logo />
            <p style={{ marginTop: 18, maxWidth: "44ch" }}>
              <span className="devanagari">प्राप्ति</span> means &ldquo;getting back&rdquo; in Sanskrit. Prapti is a student project for
              Dayananda Sagar College of Engineering, Shavige Malleshwara Hills, Kumaraswamy Layout, Bengaluru. It is not an
              official website of the college.
            </p>
          </div>
          <div>
            <h2>Use Prapti</h2>
            <ul>
              <li><Link href="/lost">Report a lost item</Link></li>
              <li><Link href="/found">Report a found item</Link></li>
              <li><Link href="/items">My reports</Link></li>
              <li><Link href="/handover">Confirm a handover</Link></li>
            </ul>
          </div>
          <div>
            <h2>Learn more</h2>
            <ul>
              <li><Link href="/how-it-works">How it works, with test results</Link></li>
              <li><Link href="/campus">Places on campus</Link></li>
              <li><a href="https://github.com/Saket207/prapti-ai">Source code</a></li>
              <li><a href="https://www.dsce.edu.in">DSCE website</a></li>
            </ul>
          </div>
        </div>
        <p className="foot-note">
          Campus photos: dsce.edu.in, and AjZock and DSCAblr on Wikimedia Commons. Item pictures: Amazon Berkeley Objects,
          CC BY 4.0. <Link href="/campus#credits">All credits</Link>
        </p>
      </div>
    </footer>
  );
}
