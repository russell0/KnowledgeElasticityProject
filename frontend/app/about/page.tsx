import { Eyebrow } from "@/components/primitives/Eyebrow";
import { strings } from "@/lib/i18n/en";

export default function AboutPage() {
  return (
    <article className="prose-invert max-w-prose space-y-6">
      <Eyebrow>about</Eyebrow>
      <h1 className="font-serif text-display leading-none">{strings.about.title}</h1>
      {strings.about.body.map((p, i) => (
        <p key={i} className="text-body-lg text-ink-90">
          {p}
        </p>
      ))}
      <h2 className="font-serif text-h2">Team</h2>
      <ul className="text-body">
        <li>Russell Hanson, PhD — principal investigator (independent researcher).</li>
        <li>Senior Research Engineer (TBA) — data infrastructure.</li>
        <li>Econometrician / Causal Inference Specialist (TBA).</li>
        <li>UX / Information Designer (contract).</li>
        <li>Domain-expert advisors across all eight domains.</li>
      </ul>
      <h2 className="font-serif text-h2">Funding</h2>
      <p className="text-body">
        24-month proposed budget: $420K–$580K. Funding sought from foundations and
        philanthropic partners. The project does not accept funding from any AI laboratory
        without strict independence agreements, per our governance policy.
      </p>
      <h2 className="font-serif text-h2">License</h2>
      <p className="text-body">
        Code is MIT-licensed. Documentation, methodology, and derived datasets are CC BY 4.0.
      </p>
    </article>
  );
}
