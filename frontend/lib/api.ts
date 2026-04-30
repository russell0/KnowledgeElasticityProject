/**
 * Typed API client. In production this would be auto-generated from the
 * OpenAPI spec via `openapi-typescript`. For the demo build we hand-author
 * the few shapes we consume and bind them to the FastAPI service.
 */

const SERVER_API_URL =
  process.env.KEO_API_URL ?? process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type DomainId =
  | "swe"
  | "math"
  | "stats"
  | "med"
  | "law"
  | "acad"
  | "enc"
  | "cs";

export interface DomainSummary {
  domain_id: DomainId;
  name: string;
  primary_effort_proxy: string;
  capability_anchor: string;
  sort_order: number;
  epsilon_hat: number | null;
  epsilon_ci_lower: number | null;
  epsilon_ci_upper: number | null;
  above_threshold: boolean;
  threshold: number;
  latest_estimate_id: string | null;
  latest_estimate_at: string | null;
  data_provenance: "synthetic" | "real";
}

export interface DomainDetail extends DomainSummary {
  description: string;
  n_observations: number;
  distance_from_threshold: number | null;
}

export interface EffortPoint {
  month: string; // ISO date
  effort_primary: number;
  effort_indexed: number;
  is_post_ai: boolean;
}

export interface CapabilityPoint {
  month: string;
  capability_index: number;
  capability_benchmark: number;
  capability_adoption: number;
  capability_expert: number;
}

export interface AIRollout {
  rollout_date: string;
  rollout_name: string;
}

export interface EstimateRecord {
  estimate_id: string;
  domain_id: DomainId;
  specification_id: string;
  estimator_name: string;
  beta_hat: number;
  beta_se: number;
  epsilon_hat: number | null;
  epsilon_ci_lower: number | null;
  epsilon_ci_upper: number | null;
  n_observations: number;
  n_clusters: number;
  n_periods: number;
  f_statistic: number | null;
  placebo_pvalue: number | null;
  estimated_at: string;
  notes: string;
  provenance: {
    input_data_hash: string;
    input_data_version: string;
    code_commit_sha: string;
    config_hash: string;
    mlflow_run_id: string;
    container_digest: string;
    data_provenance: "synthetic" | "real";
  };
}

async function get<T>(path: string): Promise<T> {
  const url = `${SERVER_API_URL}${path}`;
  const res = await fetch(url, {
    headers: { accept: "application/json" },
    next: { revalidate: 60 },
  });
  if (!res.ok) {
    throw new Error(`API ${url} → ${res.status}`);
  }
  return (await res.json()) as T;
}

async function getOptional<T>(path: string): Promise<T | null> {
  try {
    return await get<T>(path);
  } catch {
    return null;
  }
}

export const api = {
  listDomains: () => get<DomainSummary[]>("/api/v1/domains"),
  getDomain: (id: DomainId) => getOptional<DomainDetail>(`/api/v1/domains/${id}`),
  effortSeries: (id: DomainId) => getOptional<EffortPoint[]>(`/api/v1/domains/${id}/effort`),
  capabilitySeries: (id: DomainId) =>
    getOptional<CapabilityPoint[]>(`/api/v1/domains/${id}/capability`),
  estimatesForDomain: (id: DomainId) =>
    getOptional<EstimateRecord[]>(`/api/v1/domains/${id}/estimates`),
  rollouts: () => getOptional<AIRollout[]>("/api/v1/rollouts"),
  health: () => getOptional<{ status: string; version: string }>("/healthz"),
};

export const DOMAIN_COLORS: Record<DomainId, string> = {
  swe: "var(--series-swe)",
  math: "var(--series-math)",
  stats: "var(--series-stats)",
  med: "var(--series-med)",
  law: "var(--series-law)",
  acad: "var(--series-acad)",
  enc: "var(--series-enc)",
  cs: "var(--series-cs)",
};

export const DOMAIN_ORDER: DomainId[] = [
  "swe",
  "math",
  "stats",
  "med",
  "law",
  "acad",
  "enc",
  "cs",
];

export const THRESHOLD = 4.0;
