import { Eyebrow } from "@/components/primitives/Eyebrow";
import { ScatterCompare } from "@/components/charts/ScatterCompare";
import { api } from "@/lib/api";
import { strings } from "@/lib/i18n/en";

export const dynamic = "force-dynamic";

export default async function ComparePage() {
  const domains = await api.listDomains().catch(() => []);
  return (
    <article className="space-y-8">
      <header className="border-b border-rule pb-6">
        <Eyebrow>compare</Eyebrow>
        <h1 className="mt-2 font-serif text-display leading-none">{strings.compare.title}</h1>
        <p className="mt-3 max-w-prose text-body-lg text-ink-90">{strings.compare.lede}</p>
      </header>
      <ScatterCompare domains={domains} />
    </article>
  );
}
