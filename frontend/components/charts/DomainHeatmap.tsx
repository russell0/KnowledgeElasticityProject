import Link from "next/link";
import type { DomainSummary } from "@/lib/api";
import { DOMAIN_COLORS, THRESHOLD } from "@/lib/api";
import { fmtCI, fmtNumber } from "@/lib/utils/format";

interface Props {
  domains: DomainSummary[];
}

const ROW_HEIGHT = 56;
const NAME_WIDTH = 200;
const VALUE_WIDTH = 220;
const PADDING_RIGHT = 24;

export function DomainHeatmap({ domains }: Props) {
  const sorted = [...domains].sort((a, b) => a.sort_order - b.sort_order);
  const maxX = Math.max(
    8,
    ...sorted.map((d) => Math.max((d.epsilon_ci_upper ?? 0) + 0.5, (d.epsilon_hat ?? 0) + 1)),
  );
  const innerWidth = 600;
  const totalWidth = NAME_WIDTH + VALUE_WIDTH + innerWidth + PADDING_RIGHT;
  const totalHeight = ROW_HEIGHT * sorted.length + 32;

  const xScale = (x: number) => NAME_WIDTH + VALUE_WIDTH + (x / maxX) * innerWidth;
  const thresholdX = xScale(THRESHOLD);

  return (
    <figure className="card w-full overflow-x-auto p-4">
      <svg
        role="img"
        aria-label="Heatmap of effort elasticity ε across eight knowledge domains, with the AKO collapse threshold at 4 marked in accent."
        viewBox={`0 0 ${totalWidth} ${totalHeight}`}
        className="block w-full"
        style={{ minWidth: "640px" }}
      >
        <line
          x1={thresholdX}
          x2={thresholdX}
          y1={8}
          y2={totalHeight - 24}
          className="threshold-line"
        />
        <text
          x={thresholdX + 4}
          y={18}
          className="font-mono"
          fontSize="11"
          fill="var(--accent)"
        >
          ε = 4 (AKO)
        </text>

        {sorted.map((d, i) => {
          const y = 30 + i * ROW_HEIGHT;
          const eps = d.epsilon_hat ?? 0;
          const lo = d.epsilon_ci_lower ?? eps;
          const hi = d.epsilon_ci_upper ?? eps;
          const color = DOMAIN_COLORS[d.domain_id];
          const barX0 = xScale(0);
          const barX1 = xScale(eps);
          const ciX0 = xScale(lo);
          const ciX1 = xScale(hi);
          return (
            <g key={d.domain_id} role="row">
              <a
                href={`/domains/${d.domain_id}`}
                target="_self"
                xlinkHref={`/domains/${d.domain_id}`}
              >
                <rect
                  x={0}
                  y={y - 22}
                  width={totalWidth}
                  height={ROW_HEIGHT - 4}
                  fill="transparent"
                />
                <text
                  x={0}
                  y={y}
                  fontSize="14"
                  fill="var(--ink)"
                  fontFamily="var(--font-plex-sans)"
                >
                  {d.name}
                </text>
                <text
                  x={NAME_WIDTH}
                  y={y}
                  fontSize="13"
                  className="font-mono"
                  fill="var(--ink)"
                >
                  ε̂ = {fmtNumber(eps)} {fmtCI(lo, hi)}
                </text>
                <rect
                  x={ciX0}
                  y={y - 12}
                  width={Math.max(0, ciX1 - ciX0)}
                  height={14}
                  fill={color}
                  fillOpacity={0.25}
                />
                <rect
                  x={barX0}
                  y={y - 8}
                  width={Math.max(0, barX1 - barX0)}
                  height={6}
                  fill={color}
                />
              </a>
            </g>
          );
        })}

        {/* x-axis */}
        <line
          x1={NAME_WIDTH + VALUE_WIDTH}
          x2={NAME_WIDTH + VALUE_WIDTH + innerWidth}
          y1={totalHeight - 22}
          y2={totalHeight - 22}
          stroke="var(--rule)"
        />
        {Array.from({ length: Math.ceil(maxX) + 1 }).map((_, i) => {
          const x = xScale(i);
          return (
            <g key={i}>
              <line x1={x} x2={x} y1={totalHeight - 22} y2={totalHeight - 18} stroke="var(--rule)" />
              <text x={x} y={totalHeight - 6} textAnchor="middle" fontSize="11" fill="var(--mute)">
                {i}
              </text>
            </g>
          );
        })}
      </svg>
      <table className="sr-only">
        <caption>Per-domain effort elasticity estimates with 95% CI.</caption>
        <thead>
          <tr>
            <th>Domain</th><th>ε̂</th><th>CI lower</th><th>CI upper</th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((d) => (
            <tr key={d.domain_id}>
              <td>{d.name}</td>
              <td>{d.epsilon_hat}</td>
              <td>{d.epsilon_ci_lower}</td>
              <td>{d.epsilon_ci_upper}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-3 text-caption text-mute">
        The dashed line marks the AKO collapse threshold ε = 4. A bar entirely to the right
        of the line means the 95% CI is above the threshold.
      </p>
      <ul className="mt-2 flex flex-wrap gap-3 text-caption text-mute" aria-hidden>
        {sorted.map((d) => (
          <li key={d.domain_id} className="flex items-center gap-2">
            <span
              aria-hidden
              style={{ background: DOMAIN_COLORS[d.domain_id] }}
              className="inline-block h-3 w-3"
            />
            <Link href={`/domains/${d.domain_id}`} className="no-underline hover:text-accent">
              {d.name}
            </Link>
          </li>
        ))}
      </ul>
    </figure>
  );
}
