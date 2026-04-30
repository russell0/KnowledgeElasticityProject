import type { DomainSummary } from "@/lib/api";
import { DOMAIN_COLORS, THRESHOLD } from "@/lib/api";
import { fmtNumber } from "@/lib/utils/format";

interface Props {
  domains: DomainSummary[];
}

const W = 720;
const H = 480;
const PAD_LEFT = 64;
const PAD_RIGHT = 24;
const PAD_TOP = 32;
const PAD_BOTTOM = 56;

export function ScatterCompare({ domains }: Props) {
  const xMax = Math.max(8, ...domains.map((d) => (d.epsilon_ci_upper ?? 0) + 1));
  const xScale = (v: number) => PAD_LEFT + (v / xMax) * (W - PAD_LEFT - PAD_RIGHT);
  const yScale = (i: number) =>
    PAD_TOP + (i / Math.max(1, domains.length - 1)) * (H - PAD_TOP - PAD_BOTTOM);

  const sorted = [...domains].sort((a, b) => (a.epsilon_hat ?? 0) - (b.epsilon_hat ?? 0));
  return (
    <figure className="card p-4">
      <h3 className="font-serif text-h3 mb-2">Cross-domain ε̂ scatter</h3>
      <svg viewBox={`0 0 ${W} ${H}`} className="block w-full" role="img"
        aria-label="Per-domain ε̂ point estimates and 95% confidence intervals.">
        {/* threshold line */}
        <line
          x1={xScale(THRESHOLD)}
          x2={xScale(THRESHOLD)}
          y1={PAD_TOP}
          y2={H - PAD_BOTTOM}
          className="threshold-line"
        />
        <text x={xScale(THRESHOLD) + 4} y={PAD_TOP + 10} className="font-mono" fontSize={11} fill="var(--accent)">
          ε = 4
        </text>
        {Array.from({ length: Math.ceil(xMax) + 1 }).map((_, i) => (
          <g key={i}>
            <line x1={xScale(i)} x2={xScale(i)} y1={H - PAD_BOTTOM} y2={H - PAD_BOTTOM + 4} stroke="var(--rule)" />
            <text x={xScale(i)} y={H - PAD_BOTTOM + 18} textAnchor="middle" fontSize={11} fill="var(--mute)">
              {i}
            </text>
          </g>
        ))}
        {sorted.map((d, i) => {
          const eps = d.epsilon_hat ?? 0;
          const lo = d.epsilon_ci_lower ?? eps;
          const hi = d.epsilon_ci_upper ?? eps;
          const y = yScale(i);
          const color = DOMAIN_COLORS[d.domain_id];
          return (
            <g key={d.domain_id}>
              <line x1={xScale(lo)} x2={xScale(hi)} y1={y} y2={y} stroke={color} strokeOpacity={0.4} strokeWidth={4} />
              <circle cx={xScale(eps)} cy={y} r={5} fill={color} />
              <text x={PAD_LEFT - 8} y={y + 4} textAnchor="end" fontSize={12} fill="var(--ink)">
                {d.name}
              </text>
              <text x={xScale(hi) + 6} y={y + 4} fontSize={11} fill="var(--mute)" className="font-mono">
                {fmtNumber(eps)}
              </text>
            </g>
          );
        })}
      </svg>
    </figure>
  );
}
