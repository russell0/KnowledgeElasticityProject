import Link from "next/link";
import { api } from "@/lib/api";
import { DomainHeatmap } from "@/components/charts/DomainHeatmap";
import { Eyebrow } from "@/components/primitives/Eyebrow";
import { strings } from "@/lib/i18n/en";

export const dynamic = "force-dynamic"; // always read freshest data in dev

export default async function LandingPage() {
  const domains = await api.listDomains().catch(() => []);
  const above = domains.filter((d) => d.above_threshold).length;
  const lede = strings.landing.lede
    .replace("{n}", String(domains.length))
    .replace("{date}", "April 2026")
    .replace("{k}", String(above));

  return (
    <div className="space-y-12">
      <section className="border-b border-rule pb-12">
        <Eyebrow>{strings.landing.eyebrow}</Eyebrow>
        <h1 className="mt-2 font-serif text-display leading-none tracking-tight">
          {strings.landing.title}
        </h1>
        <p className="mt-4 max-w-prose text-body-lg text-ink-90">{lede}</p>
      </section>

      <section className="space-y-3">
        <Eyebrow>{strings.landing.headlineEyebrow}</Eyebrow>
        <h2 className="font-serif text-h1">{strings.landing.headlineHeading}</h2>
        <p className="max-w-prose text-body text-ink-90">
          {strings.landing.headlineCaption}
        </p>
        <DomainHeatmap domains={domains} />
        <p className="text-caption text-mute">
          {above === 0
            ? "As of this snapshot, no measured domain has its 95% CI lower bound above the AKO threshold."
            : `${above} of ${domains.length} domains exceed the threshold in their primary specification.`}
        </p>
      </section>

      <section className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <article className="border-l-4 border-rule pl-4">
          <Eyebrow>Why this project exists</Eyebrow>
          <h2 className="mt-2 font-serif text-h2">{strings.landing.questionHeading}</h2>
          {strings.landing.questionBody.map((p, i) => (
            <p key={i} className="mt-3 text-body text-ink-90">
              {p}
            </p>
          ))}
        </article>
        <article className="border-l-4 border-rule pl-4">
          <Eyebrow>{strings.landing.methodologyEyebrow}</Eyebrow>
          <h2 className="mt-2 font-serif text-h2">From model to estimate</h2>
          <p className="mt-3 text-body text-ink-90">{strings.landing.methodologyTeaser}</p>
          <p className="mt-3">
            <Link href="/methodology" className="text-body underline">
              Read the full methodology →
            </Link>
          </p>
        </article>
      </section>

      <section className="grid grid-cols-1 gap-4 md:grid-cols-4">
        {domains.map((d) => (
          <Link
            key={d.domain_id}
            href={`/domains/${d.domain_id}`}
            className="card block p-4 no-underline transition-colors hover:bg-paper-deep"
          >
            <Eyebrow>{d.domain_id}</Eyebrow>
            <p className="mt-1 font-serif text-h3">{d.name}</p>
            <p className="mt-1 text-caption text-mute">{d.primary_effort_proxy}</p>
            <p className="mt-2 font-mono tnum text-caption">
              ε̂ {d.epsilon_hat == null ? "—" : d.epsilon_hat.toFixed(2)}
            </p>
          </Link>
        ))}
      </section>
    </div>
  );
}
