import type { EstimateRecord } from "@/lib/api";
import { fmtCI, fmtNumber } from "@/lib/utils/format";

const PRIMARY = "reduced_form_did_v1";

export function SpecificationTable({ estimates }: { estimates: EstimateRecord[] }) {
  if (!estimates.length) {
    return <p className="text-caption text-mute">No estimates yet.</p>;
  }
  return (
    <table className="w-full border-collapse text-caption">
      <thead>
        <tr className="border-b border-rule text-left">
          <th className="py-2">Specification</th>
          <th className="py-2 text-right font-mono">ε̂</th>
          <th className="py-2 text-right font-mono">95% CI</th>
          <th className="py-2 text-right font-mono">F</th>
          <th className="py-2 text-right">N</th>
        </tr>
      </thead>
      <tbody>
        {estimates.map((e) => {
          const isPrimary = e.specification_id === PRIMARY;
          return (
            <tr
              key={e.estimate_id}
              className={`border-b border-rule align-baseline ${
                isPrimary ? "bg-paper-deep" : ""
              }`}
            >
              <td className="py-2">
                <span className={isPrimary ? "font-semibold" : "text-mute"}>
                  {labelFor(e.specification_id)}
                </span>
                {e.notes ? (
                  <span className="ml-2 text-caption text-mute">{e.notes}</span>
                ) : null}
              </td>
              <td className="py-2 text-right font-mono tnum">
                {e.epsilon_hat == null ? "—" : fmtNumber(e.epsilon_hat)}
              </td>
              <td className="py-2 text-right font-mono tnum">
                {fmtCI(e.epsilon_ci_lower, e.epsilon_ci_upper)}
              </td>
              <td className="py-2 text-right font-mono tnum">
                {e.f_statistic == null ? "—" : fmtNumber(e.f_statistic, 1)}
              </td>
              <td className="py-2 text-right tnum">{e.n_observations}</td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

function labelFor(specId: string): string {
  switch (specId) {
    case "reduced_form_did_v1":
      return "Reduced-form DiD (primary)";
    case "iv_2sls_v1":
      return "IV (frontier capability)";
    case "synthetic_control_v1":
      return "Synthetic control";
    case "panel_within_v1":
      return "Within-developer panel";
    default:
      return specId;
  }
}
