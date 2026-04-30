import { Eyebrow } from "@/components/primitives/Eyebrow";
import { strings } from "@/lib/i18n/en";

export default function CitePage() {
  return (
    <article className="max-w-prose space-y-6">
      <Eyebrow>cite</Eyebrow>
      <h1 className="font-serif text-display leading-none">{strings.cite.title}</h1>
      <p className="text-body">APA 7:</p>
      <pre className="card overflow-x-auto p-4 text-caption">{strings.cite.apa}</pre>
      <p className="text-body">BibTeX:</p>
      <pre className="card overflow-x-auto p-4 text-caption">{strings.cite.bibtex}</pre>
      <p className="text-caption text-mute">
        Citations include the data snapshot DOI when generated from a specific page. Once
        the project is published on OSF and Zenodo, every snapshot will mint its own DOI.
      </p>
    </article>
  );
}
