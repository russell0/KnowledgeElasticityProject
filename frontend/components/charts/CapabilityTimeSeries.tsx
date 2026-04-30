import type { CapabilityPoint } from "@/lib/api";
import { fmtMonth, fmtNumber } from "@/lib/utils/format";

interface Props {
  series: CapabilityPoint[];
  color: string;
  title: string;
}

const PAD_LEFT = 56;
const PAD_RIGHT = 16;
const PAD_TOP = 24;
const PAD_BOTTOM = 40;
const W = 1000;
const H = 280;

export function CapabilityTimeSeries({ series, color, title }: Props) {
  if (!series.length) return null;
  const xMin = new Date(series[0].month).getTime();
  const xMax = new Date(series[series.length - 1].month).getTime();
  const xScale = (iso: string) =>
    PAD_LEFT + ((new Date(iso).getTime() - xMin) / (xMax - xMin)) * (W - PAD_LEFT - PAD_RIGHT);
  const yScale = (v: number) => PAD_TOP + (1 - v) * (H - PAD_TOP - PAD_BOTTOM);

  const linePath = series
    .map((p, i) => `${i === 0 ? "M" : "L"} ${xScale(p.month)} ${yScale(p.capability_index)}`)
    .join(" ");
  const benchPath = series
    .map((p, i) => `${i === 0 ? "M" : "L"} ${xScale(p.month)} ${yScale(p.capability_benchmark)}`)
    .join(" ");
  const adoptionPath = series
    .map((p, i) => `${i === 0 ? "M" : "L"} ${xScale(p.month)} ${yScale(p.capability_adoption)}`)
    .join(" ");
  const expertPath = series
    .map((p, i) => `${i === 0 ? "M" : "L"} ${xScale(p.month)} ${yScale(p.capability_expert)}`)
    .join(" ");

  return (
    <figure className="card w-full overflow-x-auto p-4">
      <h3 className="font-serif text-h3 mb-2">{title}</h3>
      <svg viewBox={`0 0 ${W} ${H}`} className="block w-full" role="img" aria-label={title}>
        {[0, 0.25, 0.5, 0.75, 1].map((v) => {
          const y = yScale(v);
          return (
            <g key={v}>
              <line x1={PAD_LEFT} x2={W - PAD_RIGHT} y1={y} y2={y} stroke="var(--rule)" strokeOpacity={0.5} />
              <text x={8} y={y + 4} fontSize="11" fill="var(--mute)" className="font-mono">
                {fmtNumber(v, 2)}
              </text>
            </g>
          );
        })}
        <path d={benchPath} stroke="var(--ink-50)" strokeWidth={1} strokeDasharray="3 3" fill="none" />
        <path d={adoptionPath} stroke="var(--ink-50)" strokeWidth={1} strokeDasharray="2 4" fill="none" />
        <path d={expertPath} stroke="var(--ink-50)" strokeWidth={1} strokeDasharray="6 2" fill="none" />
        <path d={linePath} stroke={color} strokeWidth={2.5} fill="none" />
        {[xMin, xMin + (xMax - xMin) * 0.5, xMax].map((t, i) => (
          <text
            key={i}
            x={PAD_LEFT + ((t - xMin) / (xMax - xMin)) * (W - PAD_LEFT - PAD_RIGHT)}
            y={H - PAD_BOTTOM + 18}
            fontSize="11"
            fill="var(--mute)"
            textAnchor="middle"
          >
            {fmtMonth(new Date(t).toISOString())}
          </text>
        ))}
      </svg>
      <p className="mt-2 text-caption text-mute">
        Composite κ in solid; three components (benchmark, adoption, expert) in dashed
        gray. Bounded to [0, 1].
      </p>
    </figure>
  );
}
