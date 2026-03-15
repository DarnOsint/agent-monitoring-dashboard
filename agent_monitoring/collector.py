"""Metrics collection engine — latency, tokens, cost, and error tracking."""

from __future__ import annotations

import time
from typing import Any

from pydantic import BaseModel, Field


class MetricRecord(BaseModel):
    """A single metric data point."""

    agent_id: str
    metric_type: str
    value: Any
    timestamp: float = Field(default_factory=time.time)


class MetricsCollector:
    """Collect and store per-agent operational metrics.

    All recorded data is kept in memory and can be queried for
    dashboards, alerts, or report generation.
    """

    def __init__(self) -> None:
        self._records: list[MetricRecord] = []
        self._errors: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Recording helpers
    # ------------------------------------------------------------------

    def record_latency(self, agent_id: str, latency_seconds: float) -> MetricRecord:
        """Record a latency measurement (in seconds) for an agent."""
        record = MetricRecord(
            agent_id=agent_id,
            metric_type="latency",
            value=latency_seconds,
        )
        self._records.append(record)
        return record

    def record_tokens(
        self,
        agent_id: str,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> MetricRecord:
        """Record token usage for an agent invocation."""
        record = MetricRecord(
            agent_id=agent_id,
            metric_type="tokens",
            value={
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
            },
        )
        self._records.append(record)
        return record

    def record_cost(self, agent_id: str, cost_usd: float) -> MetricRecord:
        """Record a cost entry (USD) for an agent invocation."""
        record = MetricRecord(
            agent_id=agent_id,
            metric_type="cost",
            value=cost_usd,
        )
        self._records.append(record)
        return record

    def record_error(
        self,
        agent_id: str,
        error_message: str,
        error_type: str = "generic",
    ) -> MetricRecord:
        """Record an error event for an agent."""
        record = MetricRecord(
            agent_id=agent_id,
            metric_type="error",
            value={"message": error_message, "type": error_type},
        )
        self._records.append(record)
        self._errors.append(
            {
                "agent_id": agent_id,
                "message": error_message,
                "type": error_type,
                "timestamp": record.timestamp,
            }
        )
        return record

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def get_records(
        self,
        agent_id: str | None = None,
        metric_type: str | None = None,
    ) -> list[MetricRecord]:
        """Return stored records, optionally filtered."""
        results = self._records
        if agent_id is not None:
            results = [r for r in results if r.agent_id == agent_id]
        if metric_type is not None:
            results = [r for r in results if r.metric_type == metric_type]
        return results

    def get_errors(self, agent_id: str | None = None) -> list[dict[str, Any]]:
        """Return recorded errors, optionally filtered by agent."""
        if agent_id is not None:
            return [e for e in self._errors if e["agent_id"] == agent_id]
        return list(self._errors)
