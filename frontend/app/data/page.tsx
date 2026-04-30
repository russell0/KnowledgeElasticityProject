import { Eyebrow } from "@/components/primitives/Eyebrow";
import { strings } from "@/lib/i18n/en";

const SOURCES = [
  {
    domain: "swe",
    name: "Stack Exchange Data Dump",
    license: "CC BY-SA 4.0",
    cadence: "Quarterly",
    cost: "Free",
    notes: "Primary effort proxy for Software Engineering. We aggregate to monthly counts.",
  },
  {
    domain: "swe",
    name: "GitHub Archive (BigQuery)",
    license: "Project-specific",
    cadence: "Daily",
    cost: "$200/mo",
    notes: "Monthly commit, PR, README aggregates. Cost-controlled queries only.",
  },
  {
    domain: "math, acad",
    name: "arXiv (OAI-PMH + S3)",
    license: "Mostly CC0 metadata; content varies",
    cadence: "Daily",
    cost: "Free + S3 egress",
    notes: "Metadata only. Monthly submission counts by subject classification.",
  },
  {
    domain: "med",
    name: "PubMed (NCBI E-utilities + bulk)",
    license: "US public domain",
    cadence: "Daily",
    cost: "Free",
    notes: "Monthly publication counts by MeSH category.",
  },
  {
    domain: "law",
    name: "CourtListener (Free Law Project)",
    license: "Public domain (federal)",
    cadence: "Daily",
    cost: "Free",
    notes: "Federal opinions only in v1. State courts deferred.",
  },
  {
    domain: "acad, enc",
    name: "OpenAlex",
    license: "CC0",
    cadence: "Monthly",
    cost: "Free",
    notes: "Most permissive source. ~50 mapped concepts via the API.",
  },
  {
    domain: "enc",
    name: "Wikipedia / Wikimedia Statistics",
    license: "CC BY-SA 4.0",
    cadence: "Monthly",
    cost: "Free",
    notes: "Editor counts and edit volumes pre-aggregated by Wikimedia.",
  },
  {
    domain: "cs",
    name: "Reddit Pushshift archive",
    license: "Reddit ToS / archive program",
    cadence: "Best-effort",
    cost: "Storage only",
    notes: "Top product subreddits. Post-2023 ToS shift documented.",
  },
  {
    domain: "all",
    name: "HELM benchmark scrape",
    license: "Apache 2.0 / CC BY 4.0",
    cadence: "Per-release",
    cost: "Free",
    notes: "Frontier capability scores by task category.",
  },
];

export default function DataSourcesPage() {
  return (
    <article className="space-y-8">
      <header className="border-b border-rule pb-6">
        <Eyebrow>data</Eyebrow>
        <h1 className="mt-2 font-serif text-display leading-none">{strings.data.title}</h1>
        <p className="mt-3 max-w-prose text-body-lg text-ink-90">{strings.data.lede}</p>
      </header>
      <table className="w-full text-caption">
        <thead className="border-b border-rule text-left">
          <tr>
            <th className="py-2">Source</th>
            <th>Domain</th>
            <th>License</th>
            <th>Cadence</th>
            <th>Cost</th>
            <th>Notes</th>
          </tr>
        </thead>
        <tbody>
          {SOURCES.map((s) => (
            <tr key={s.name} className="border-b border-rule align-baseline">
              <td className="py-2 font-medium">{s.name}</td>
              <td className="text-mute">{s.domain}</td>
              <td>{s.license}</td>
              <td>{s.cadence}</td>
              <td className="font-mono tnum">{s.cost}</td>
              <td className="text-mute">{s.notes}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </article>
  );
}
