import Link from "next/link";

export function Wordmark({ small = false }: { small?: boolean }) {
  return (
    <Link
      href="/"
      className={`font-serif font-bold text-ink no-underline ${
        small ? "text-h3" : "text-h2"
      }`}
      aria-label="Knowledge Elasticity Observatory home"
    >
      Knowledge Elasticity Observatory
    </Link>
  );
}
