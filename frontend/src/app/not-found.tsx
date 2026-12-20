import Link from "next/link";

export default function NotFound() {
  return (
    <div className="page page-sun">
      <div className="shell lost-page">
        <img src="/items/black-backpack.webp" alt="" />
        <div>
          <h1>Even this page is lost.</h1>
          <p>Nobody has reported it yet. Let&rsquo;s go back to the start.</p>
          <Link href="/" className="btn btn-main">Go to the home page</Link>
        </div>
      </div>
    </div>
  );
}
