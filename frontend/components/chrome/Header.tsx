import Link from "next/link";
import { Wordmark } from "@/components/primitives/Wordmark";
import { strings } from "@/lib/i18n/en";

export function Header({ updatedAt }: { updatedAt?: string }) {
  return (
    <header className="border-b border-rule bg-paper">
      <div className="mx-auto flex max-w-wide items-center justify-between px-6 py-5">
        <Wordmark small />
        <nav aria-label="Primary" className="hidden items-center gap-6 md:flex">
          <Link href="/" className="text-caption no-underline hover:text-accent">
            {strings.nav.domains}
          </Link>
          <Link href="/methodology" className="text-caption no-underline hover:text-accent">
            {strings.nav.methodology}
          </Link>
          <Link href="/data" className="text-caption no-underline hover:text-accent">
            {strings.nav.data}
          </Link>
          <Link href="/compare" className="text-caption no-underline hover:text-accent">
            {strings.nav.compare}
          </Link>
          <Link href="/about" className="text-caption no-underline hover:text-accent">
            {strings.nav.about}
          </Link>
          <Link href="/cite" className="text-caption no-underline hover:text-accent">
            {strings.nav.cite}
          </Link>
          <Link href="/api-docs" className="text-caption no-underline hover:text-accent">
            {strings.nav.api}
          </Link>
        </nav>
        {updatedAt ? (
          <span className="hidden text-caption text-mute md:inline">Updated {updatedAt}</span>
        ) : null}
      </div>
    </header>
  );
}
