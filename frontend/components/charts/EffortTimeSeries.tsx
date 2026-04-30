import type { AIRollout, EffortPoint } from "@/lib/api";
import { fmtMonth, fmtNumber } from "@/lib/utils/format";

interface Props {
  series: EffortPoint[];
  rollouts: AIRollout[];
  color: string;
  title: string;
}

const PAD_LEFT = 56;
const PAD_RIGHT = 16;
const PAD_TOP = 24;
const PAD_BOTTOM = 40;
const W = 1000;
const H = 320;

export function EffortTimeSeries({ series, rollouts, color, title }: Props) {
  if (!series.length) return null;
  const xMin = new Date(series[0].month).getTime();
  const xMax = new Date(series[series.length - 1].month).getTime();
  const yVals = series.map((p) => p.effort_indexed);
  const yMin = Math.max(0, Math.min(...yVals) - 5);
  const yMax = Math.max(...yVals) + 5;

  const xScale = (iso: string) =>
    PAD_LEFT + ((new Date(iso).getTime() - xMin) / (xMax - xMin)) * (W - PAD_LEFT - PAD_RIGHT);
  const yScale = (v: number) =>
    PAD_TOP + (1 - (v - yMin) / (yMax - yMin)) * (H - PAD_TOP - PAD_BOTTOM);

  const path = series
    .map((p, i) => `${i === 0 ? "M" : "L"} ${xScale(p.month)} ${yScale(p.effort_indexed)}`)
    .join(" ");

  // Baseline-band shading.
  const baselineEnd = series.findIndex((p) => p.is_post_ai);
  const baselineX = baselineEnd >= 0 ? xScale(series[baselineEnd].month) : null;

  return (
    <figure className="card w-full overflow-x-auto p-4">
      <h3 className="font-serif text-h3 mb-2">{title}</h3>
      <svg viewBox={`0 0 ${W} ${H}`} className="block w-full" role="img" aria-label={title}>
        {baselineX !== null ? (
          <rect
            x={PAD_LEFT}
            width={Math.max(0, baselineX - PAD_LEFT)}
            y={PAD_TOP}
            height={H - PAD_TOP - PAD_BOTTOM}
            className="baseline-band"
          />
        ) : null}

        {/* y-axis grid */}
        {Array.from({ length: 5 }).map((_, i) => {
          const v = yMin + ((yMax - yMin) * i) / 4;
          const y = yScale(v);
          return (
            <g key={i}>
              <line
                x1={PAD_LEFT}
                x2={W - PAD_RIGHT}
                y1={y}
                y2={y}
                stroke="var(--rule)"
                strokeOpacity={0.5}
              />
              <text x={8} y={y + 4} fontSize="11" fill="var(--mute)" className="font-mono">
                {fmtNumber(v, 0)}
              </text>
            </g>
          );
        })}

        {/* x-axis labels */}
        {[xMin, xMin + (xMax - xMin) * 0.25, xMin + (xMax - xMin) * 0.5, xMin + (xMax - xMin) * 0.75, xMax].map(
          (t, i) => (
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
          ),
        )}

        {/* Rollout markers */}
        {rollouts
          .filter((r) => {
            const t = new Date(r.rollout_date).getTime();
            return t >= xMin && t <= xMax;
          })
          .map((r) => {
            const x = xScale(r.rollout_date);
            return (
              <g key={r.rollout_name}>
                <line
                  x1={x}
                  x2={x}
                  y1={PAD_TOP}
                  y2={H - PAD_BOTTOM}
                  stroke="var(--mute)"
                  strokeDasharray="3 3"
                  strokeOpacity={0.6}
                />
                <text
                  x={x + 3}
                  y={PAD_TOP + 12}
                  fontSize="10"
                  fill="var(--mute)"
                  className="font-mono"
                >
                  {r.rollout_name}
                </text>
              </g>
            );
          })}

        <path d={path} stroke={color} strokeWidth={2} fill="none" />
      </svg>
      <p className="mt-2 text-caption text-mute">
        Indexed to 100 at the pre-AI baseline (Jan 2018 – Oct 2022, shaded). Vertical
        dashed lines mark major AI rollouts.
      </p>
    </figure>
  );
}
