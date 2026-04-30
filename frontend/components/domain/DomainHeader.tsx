import type { DomainDetail } from "@/lib/api";
import { THRESHOLD } from "@/lib/api";
import { Eyebrow } from "@/components/primitives/Eyebrow";
import { fmtCI, fmtCount, fmtNumber } from "@/lib/utils/format";

export function DomainHeader({ d }: { d: DomainDetail }) {
  const eps = d.epsilon_hat ?? 0;
  const distance = d.distance_from_threshold ?? 0;
  const distanceLabel =
    distance > 4
      ? "well below threshold"
      : distance > 2
        ? "below threshold"
        : "near threshold";

  return (
    <header className="border-b border-rule pb-6">
      <Eyebrow>{d.domain_id} · domain</Eyebrow>
      <h1 className="mt-1 font-serif text-display leading-none">{d.name}</h1>
      <p className="mt-3 max-w-prose text-body-lg text-ink-90">{d.description}</p>

      <div className="mt-6 grid grid-cols-1 gap-6 md:grid-cols-3">
        <div>
          <Eyebrow>Effort elasticity ε̂</Eyebrow>
          <p className="mt-1 font-mono text-h2 tnum">{fmtNumber(eps)}</p>
          <p className="mt-1 font-mono text-caption text-mute tnum">
            95% CI: {fmtCI(d.epsilon_ci_lower, d.epsilon_ci_upper)}
          </p>
        </div>
        <div>
          <Eyebrow>Distance from collapse</Eyebrow>
          <p className="mt-1 font-mono text-h2 tnum">{fmtNumber(distance)}</p>
          <p className="mt-1 text-caption text-mute">
            {distanceLabel} (threshold ε = {THRESHOLD})
          </p>
        </div>
        <div>
          <Eyebrow>Sample</Eyebrow>
          <p className="mt-1 font-mono text-h2 tnum">{fmtCount(d.n_observations)}</p>
          <p className="mt-1 text-caption text-mute">monthly observations</p>
        </div>
      </div>
    </header>
  );
}
