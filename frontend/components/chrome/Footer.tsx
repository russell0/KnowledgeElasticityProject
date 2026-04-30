import Link from "next/link";
import { strings } from "@/lib/i18n/en";

export function Footer() {
  return (
    <footer className="mt-24 border-t border-rule bg-paper">
      <div className="mx-auto grid max-w-wide grid-cols-1 gap-8 px-6 py-10 md:grid-cols-4">
        <div>
          <p className="font-serif text-h3 leading-tight">Knowledge Elasticity Observatory</p>
          <p className="mt-2 text-caption text-mute">
            A scientific instrument for measuring how AI changes human learning.
          </p>
        </div>
        <div>
          <p className="eyebrow mb-2">{strings.footer.project}</p>
          <ul className="space-y-1 text-caption">
            <li><Link href="/about">About</Link></li>
            <li><Link href="/methodology">Methodology</Link></li>
            <li><Link href="/cite">Citation</Link></li>
          </ul>
        </div>
        <div>
          <p className="eyebrow mb-2">{strings.footer.data}</p>
          <ul className="space-y-1 text-caption">
            <li><Link href="/data">Data sources</Link></li>
            <li><Link href="/api-docs">API documentation</Link></li>
          </ul>
        </div>
        <div>
          <p className="eyebrow mb-2">Contact</p>
          <ul className="space-y-1 text-caption">
            <li>{strings.footer.contact}</li>
            <li>
              <a href="https://github.com/example/keo" rel="noopener noreferrer">
                GitHub
              </a>
            </li>
            <li>License: MIT (code), CC BY 4.0 (data)</li>
          </ul>
        </div>
      </div>
      <div className="border-t border-rule">
        <div className="mx-auto max-w-wide px-6 py-4 text-caption text-mute">
          © 2026 KEO project. Pre-registered on OSF (DOI pending) and the AEA RCT Registry.
        </div>
      </div>
    </footer>
  );
}
