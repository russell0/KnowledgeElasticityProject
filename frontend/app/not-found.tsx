import Link from "next/link";

export default function NotFound() {
  return (
    <article className="max-w-prose space-y-4">
      <h1 className="font-serif text-display leading-none">Page not found</h1>
      <p className="text-body">The page you requested does not exist.</p>
      <p>
        <Link href="/" className="text-body underline">
          Return to the dashboard
        </Link>
      </p>
    </article>
  );
}
