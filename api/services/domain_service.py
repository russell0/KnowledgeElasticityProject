"""Service layer: composes repositories into API response models."""
from __future__ import annotations

from typing import cast

from ..models.domain import DomainDetail, DomainId, DomainSummary
from ..models.estimate import EstimateRecord, ProvenanceInfo
from ..models.timeseries import AIRollout, CapabilityPoint, EffortPoint
from ..repositories.domain_repo import DomainRepository
from ..repositories.estimate_repo import EstimateRepository
from ..repositories.panel_repo import PanelRepository

THRESHOLD = 4.0


class DomainService:
    def __init__(
        self,
        domains: DomainRepository,
        estimates: EstimateRepository,
        panel: PanelRepository,
    ) -> None:
        self.domains = domains
        self.estimates = estimates
        self.panel = panel

    def list_domains(self) -> list[DomainSummary]:
        latest = self.estimates.latest_per_domain()
        out: list[DomainSummary] = []
        for d in self.domains.list_all():
            est = latest.get(d["domain_id"])
            out.append(self._summary_from(d, est))
        return out

    def get_domain(self, domain_id: DomainId) -> DomainDetail | None:
        d = self.domains.get(domain_id)
        if d is None:
            return None
        latest = self.estimates.latest_per_domain().get(domain_id)
        descriptions = self.domains.get_descriptions()
        summary = self._summary_from(d, latest)
        n_obs = self.panel.n_observations(domain_id)
        eps = summary.epsilon_hat
        distance = abs(eps - THRESHOLD) if eps is not None else None
        return DomainDetail(
            **summary.model_dump(),
            description=descriptions.get(domain_id, ""),
            n_observations=n_obs,
            distance_from_threshold=distance,
        )

    def effort_series(self, domain_id: DomainId) -> list[EffortPoint]:
        return [EffortPoint(**p) for p in self.panel.effort_series(domain_id)]

    def capability_series(self, domain_id: DomainId) -> list[CapabilityPoint]:
        return [CapabilityPoint(**p) for p in self.panel.capability_series(domain_id)]

    def estimates_for_domain(self, domain_id: DomainId) -> list[EstimateRecord]:
        return [_to_estimate_record(e) for e in self.estimates.list_for_domain(domain_id)]

    def get_estimate(self, estimate_id: str) -> EstimateRecord | None:
        e = self.estimates.get_by_id(estimate_id)
        return _to_estimate_record(e) if e else None

    def ai_rollouts(self) -> list[AIRollout]:
        return [AIRollout(**r) for r in self.panel.ai_rollouts()]

    @staticmethod
    def _summary_from(d: dict, est: dict | None) -> DomainSummary:
        eps = float(est["epsilon_hat"]) if est else None
        ci_lo = float(est["epsilon_ci_lower"]) if est else None
        ci_hi = float(est["epsilon_ci_upper"]) if est else None
        return DomainSummary(
            domain_id=cast(DomainId, d["domain_id"]),
            name=d["name"],
            primary_effort_proxy=d["primary_effort_proxy"],
            capability_anchor=d["capability_anchor"],
            sort_order=int(d["sort_order"]),
            epsilon_hat=eps,
            epsilon_ci_lower=ci_lo,
            epsilon_ci_upper=ci_hi,
            above_threshold=(ci_lo is not None and ci_lo > THRESHOLD),
            latest_estimate_id=est["estimate_id"] if est else None,
            latest_estimate_at=str(est["estimated_at"]) if est else None,
            data_provenance=est["data_provenance"] if est else "synthetic",
        )


def _to_estimate_record(e: dict) -> EstimateRecord:
    return EstimateRecord(
        estimate_id=e["estimate_id"],
        domain_id=e["domain_id"],
        specification_id=e["specification_id"],
        estimator_name=e["estimator_name"],
        beta_hat=float(e["beta_hat"]),
        beta_se=float(e["beta_se"]),
        epsilon_hat=float(e["epsilon_hat"]) if e["epsilon_hat"] is not None else None,
        epsilon_ci_lower=float(e["epsilon_ci_lower"]) if e["epsilon_ci_lower"] is not None else None,
        epsilon_ci_upper=float(e["epsilon_ci_upper"]) if e["epsilon_ci_upper"] is not None else None,
        n_observations=int(e["n_observations"]),
        n_clusters=int(e["n_clusters"]),
        n_periods=int(e["n_periods"]),
        f_statistic=float(e["f_statistic"]) if e["f_statistic"] is not None else None,
        placebo_pvalue=float(e["placebo_pvalue"]) if e["placebo_pvalue"] is not None else None,
        estimated_at=e["estimated_at"],
        notes=e.get("notes", "") or "",
        provenance=ProvenanceInfo(
            input_data_hash=e["input_data_hash"],
            input_data_version=e["input_data_version"],
            code_commit_sha=e["code_commit_sha"],
            config_hash=e["config_hash"],
            mlflow_run_id=e["mlflow_run_id"],
            container_digest=e["container_digest"],
            data_provenance=e["data_provenance"],
        ),
    )
