import { notFound } from "next/navigation";
import { api, DOMAIN_COLORS, DOMAIN_ORDER, type DomainId } from "@/lib/api";
import { DomainHeader } from "@/components/domain/DomainHeader";
import { EffortTimeSeries } from "@/components/charts/EffortTimeSeries";
import { CapabilityTimeSeries } from "@/components/charts/CapabilityTimeSeries";
import { SpecificationTable } from "@/components/domain/SpecificationTable";
import { CaveatPanel } from "@/components/domain/CaveatPanel";
import { Eyebrow } from "@/components/primitives/Eyebrow";
import { strings } from "@/lib/i18n/en";

interface Params {
  domain_id: DomainId;
}

export async function generateStaticParams(): Promise<Params[]> {
  return DOMAIN_ORDER.map((d) => ({ domain_id: d }));
}

export const dynamic = "force-dynamic";

export default async function DomainDetailPage({ params }: { params: Promise<Params> }) {
  const { domain_id } = await params;
  if (!DOMAIN_ORDER.includes(domain_id)) notFound();

  const [detail, effort, capability, estimates, rollouts] = await Promise.all([
    api.getDomain(domain_id),
    api.effortSeries(domain_id),
    api.capabilitySeries(domain_id),
    api.estimatesForDomain(domain_id),
    api.rollouts(),
  ]);

  if (!detail) notFound();

  const color = DOMAIN_COLORS[domain_id];

  return (
    <article className="space-y-10">
      <DomainHeader d={detail} />

      <section className="space-y-3">
        <Eyebrow>{strings.domain.summaryEyebrow}</Eyebrow>
        <h2 className="font-serif text-h2">{strings.domain.effortHeading}</h2>
        <EffortTimeSeries
          series={effort ?? []}
          rollouts={rollouts ?? []}
          color={color}
          title={`${detail.name} — effort proxy (indexed to baseline = 100)`}
        />
      </section>

      <section className="space-y-3">
        <h2 className="font-serif text-h2">{strings.domain.capabilityHeading}</h2>
        <CapabilityTimeSeries
          series={capability ?? []}
          color={color}
          title={`${detail.name} — AI capability index κ`}
        />
      </section>

      <section className="space-y-3">
        <h2 className="font-serif text-h2">{strings.domain.specsHeading}</h2>
        <SpecificationTable estimates={estimates ?? []} />
      </section>

      <section>
        <CaveatPanel domainId={domain_id} />
      </section>

      <section className="card p-5 text-caption">
        <Eyebrow>{strings.domain.reproduceHeading}</Eyebrow>
        <ul className="mt-3 space-y-1 font-mono tnum text-mute">
          <li>data version: {detail.latest_estimate_at ?? "—"}</li>
          <li>estimate id: {detail.latest_estimate_id ?? "—"}</li>
          <li>
            command:{" "}
            <code>make reproduce ESTIMATE_ID={detail.latest_estimate_id ?? "<id>"}</code>
          </li>
          <li>
            data provenance:{" "}
            <span className="rounded bg-paper-deep px-1">{detail.data_provenance}</span>
          </li>
        </ul>
      </section>
    </article>
  );
}
