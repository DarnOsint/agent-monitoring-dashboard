"""Reporting engine — daily, weekly, cost breakdowns in HTML and JSON."""

from __future__ import annotations

import json
import time
from typing import Any

from agent_monitoring.collector import MetricsCollector


class Reporter:
    """Generate human- and machine-readable reports from collected metrics."""

    def __init__(self, collector: MetricsCollector) -> None:
        self._collector = collector

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _filter_records_by_age(self, seconds: float) -> list[Any]:
        cutoff = time.time() - seconds
        return [r for r in self._collector._records if r.timestamp >= cutoff]

    def _aggregate_costs(self, records: list[Any]) -> dict[str, float]:
        costs: dict[str, float] = {}
        for r in records:
            if r.metric_type == "cost":
                costs[r.agent_id] = costs.get(r.agent_id, 0.0) + r.value
        return costs

    # ------------------------------------------------------------------
    # Report generators
    # ------------------------------------------------------------------

    def daily_report(self) -> dict[str, Any]:
        """Build a report covering the last 24 hours."""
        records = self._filter_records_by_age(86_400)
        costs = self._aggregate_costs(records)
        errors = [r for r in records if r.metric_type == "error"]
        latencies = [r.value for r in records if r.metric_type == "latency"]
        return {
            "period": "daily",
            "total_records": len(records),
            "total_cost_usd": round(sum(costs.values()), 6),
            "cost_by_agent": costs,
            "error_count": len(errors),
            "avg_latency": round(sum(latencies) / len(latencies), 4) if latencies else None,
        }

    def weekly_summary(self) -> dict[str, Any]:
        """Build a summary covering the last 7 days."""
        records = self._filter_records_by_age(86_400 * 7)
        costs = self._aggregate_costs(records)
        errors = [r for r in records if r.metric_type == "error"]
        latencies = [r.value for r in records if r.metric_type == "latency"]
        return {
            "period": "weekly",
            "total_records": len(records),
            "total_cost_usd": round(sum(costs.values()), 6),
            "cost_by_agent": costs,
            "error_count": len(errors),
            "avg_latency": round(sum(latencies) / len(latencies), 4) if latencies else None,
        }

    def cost_breakdown(self) -> dict[str, Any]:
        """Return a per-agent cost breakdown across all time."""
        costs = self._aggregate_costs(self._collector._records)
        return {
            "total_cost_usd": round(sum(costs.values()), 6),
            "by_agent": costs,
        }

    # ------------------------------------------------------------------
    # Export formats
    # ------------------------------------------------------------------

    def to_html(self, report: dict[str, Any] | None = None) -> str:
        """Render a report dict as a simple HTML page."""
        if report is None:
            report = self.daily_report()
        rows = ""
        for key, value in report.items():
            rows += f"<tr><td><strong>{key}</strong></td><td>{value}</td></tr>\n"
        return (
            "<!DOCTYPE html>\n<html>\n<head><title>Agent Monitoring Report</title></head>\n"
            "<body>\n<h1>Agent Monitoring Report</h1>\n"
            f"<table border='1' cellpadding='6'>\n{rows}</table>\n"
            "</body>\n</html>"
        )

    def to_json(self, report: dict[str, Any] | None = None) -> str:
        """Serialize a report dict to a JSON string."""
        if report is None:
            report = self.daily_report()
        return json.dumps(report, indent=2)
