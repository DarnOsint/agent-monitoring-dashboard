"""Alerting system — configurable rules, evaluation, and notification."""

from __future__ import annotations

import time
from typing import Any, Callable

from pydantic import BaseModel, Field


class AlertRule(BaseModel):
    """A single alert rule definition."""

    name: str
    metric_type: str
    threshold: float
    comparison: str = "gt"  # gt | lt | gte | lte | eq
    description: str = ""


class AlertEvent(BaseModel):
    """A triggered alert event."""

    rule_name: str
    agent_id: str
    metric_value: Any
    threshold: float
    triggered_at: float = Field(default_factory=time.time)
    notified: bool = False


class AlertManager:
    """Manage alert rules, evaluate incoming metrics, and dispatch notifications."""

    _COMPARISONS: dict[str, Callable[[float, float], bool]] = {
        "gt": lambda v, t: v > t,
        "lt": lambda v, t: v < t,
        "gte": lambda v, t: v >= t,
        "lte": lambda v, t: v <= t,
        "eq": lambda v, t: v == t,
    }

    def __init__(self) -> None:
        self._rules: list[AlertRule] = []
        self._history: list[AlertEvent] = []
        self._notification_callbacks: list[Callable[[AlertEvent], None]] = []

    # ------------------------------------------------------------------
    # Rule management
    # ------------------------------------------------------------------

    def add_rule(
        self,
        name: str,
        metric_type: str,
        threshold: float,
        comparison: str = "gt",
        description: str = "",
    ) -> AlertRule:
        """Register a new alert rule."""
        rule = AlertRule(
            name=name,
            metric_type=metric_type,
            threshold=threshold,
            comparison=comparison,
            description=description,
        )
        self._rules.append(rule)
        return rule

    # ------------------------------------------------------------------
    # Evaluation
    # ------------------------------------------------------------------

    def check_alerts(
        self,
        agent_id: str,
        metric_type: str,
        value: float,
    ) -> list[AlertEvent]:
        """Evaluate all matching rules against a metric value.

        Returns a list of newly triggered alert events.
        """
        triggered: list[AlertEvent] = []
        for rule in self._rules:
            if rule.metric_type != metric_type:
                continue
            cmp_fn = self._COMPARISONS.get(rule.comparison)
            if cmp_fn is None:
                continue
            if cmp_fn(value, rule.threshold):
                event = AlertEvent(
                    rule_name=rule.name,
                    agent_id=agent_id,
                    metric_value=value,
                    threshold=rule.threshold,
                )
                self._history.append(event)
                triggered.append(event)
        return triggered

    # ------------------------------------------------------------------
    # Notification
    # ------------------------------------------------------------------

    def notify(self, event: AlertEvent) -> None:
        """Dispatch an alert event to all registered callbacks."""
        for callback in self._notification_callbacks:
            callback(event)
        event.notified = True

    def register_callback(self, callback: Callable[[AlertEvent], None]) -> None:
        """Register a notification callback."""
        self._notification_callbacks.append(callback)

    # ------------------------------------------------------------------
    # History
    # ------------------------------------------------------------------

    def get_history(
        self,
        agent_id: str | None = None,
        rule_name: str | None = None,
    ) -> list[AlertEvent]:
        """Return past alert events, optionally filtered."""
        results = self._history
        if agent_id is not None:
            results = [e for e in results if e.agent_id == agent_id]
        if rule_name is not None:
            results = [e for e in results if e.rule_name == rule_name]
        return results
