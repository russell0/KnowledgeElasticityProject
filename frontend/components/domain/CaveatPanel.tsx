import type { DomainId } from "@/lib/api";

const CAVEATS: Record<DomainId, string[]> = {
  swe: [
    "Stack Overflow activity peaked in 2014–2015 and has declined since; we control for the pre-AI trend with calendar-month FEs but residual mis-specification cannot be ruled out.",
    "GitHub commit counts include automated commits; the secondary proxy averages PR+review+commit activity to dampen this.",
    "Copilot adoption is correlated with developer skill, biasing simple regressions; the IV specification uses frontier-capability scores as an exogenous instrument.",
  ],
  math: [
    "arXiv math submissions have a long tail; we use monthly counts of new submissions, not citation-weighted aggregates.",
    "Reasoning models (o1) post-date most of our panel; the Aug 2025 Claude 4 ramp is barely identified yet.",
  ],
  stats: [
    "CrossValidated traffic patterns interact with Kaggle competition cycles; donut DiD around big competitions is a robustness check.",
  ],
  med: [
    "Specialty-level heterogeneity is large (radiology vs. primary care vs. surgery); the headline number is an average across MeSH categories.",
    "AI deployment in clinical practice lags benchmark capability by months to years.",
  ],
  law: [
    "Federal opinions only; state and international jurisdictions are not in v1.",
    "Bar associations gate AI adoption; capability and adoption diverge.",
  ],
  acad: [
    "OpenAlex coverage varies by discipline; humanities are under-counted relative to STEM.",
    "Citation lags blur the post-AI signal in the most recent 12–18 months.",
  ],
  enc: [
    "Wikipedia editor counts include bots and IP edits in early years; we filter bot edits but residual measurement error remains.",
    "Topic classification uses Wikipedia's category graph, which has known boundary ambiguities.",
  ],
  cs: [
    "Reddit data quality breaks at the 2023 API restriction; pre/post comparison must account for the shift in archive coverage.",
    "Most customer-support data is proprietary; public proxies are noisy.",
  ],
};

export function CaveatPanel({ domainId }: { domainId: DomainId }) {
  const items = CAVEATS[domainId] ?? [];
  return (
    <section aria-labelledby="caveats-heading" className="card p-5">
      <h2 id="caveats-heading" className="eyebrow mb-3">
        Known limitations and confounders
      </h2>
      <ol className="list-decimal pl-6 text-caption">
        {items.map((c, i) => (
          <li key={i} className="mb-2 text-ink-90">
            {c}
          </li>
        ))}
      </ol>
    </section>
  );
}
