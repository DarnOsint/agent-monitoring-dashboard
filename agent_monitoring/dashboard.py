"""Central dashboard controller for the agent monitoring fleet."""

from __future__ import annotations

import time
from typing import Any

from pydantic import BaseModel, Field


class AgentInfo(BaseModel):
    """Registered agent metadata and current state."""

    agent_id: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    registered_at: float = Field(default_factory=time.time)
    status: str = "unknown"


class Dashboard:
    """Main entry point for fleet-wide monitoring.

    Register agents, query their status, pull aggregated metrics,
    and generate human-readable reports.
    """

    def __init__(self) -> None:
        self._agents: dict[str, AgentInfo] = {}

    # ------------------------------------------------------------------
    # Agent registration
    # ------------------------------------------------------------------

    def register_agent(
        self,
        agent_id: str,
        metadata: dict[str, Any] | None = None,
    ) -> AgentInfo:
        """Register a new agent (or update an existing one)."""
        info = AgentInfo(
            agent_id=agent_id,
            metadata=metadata or {},
        )
        self._agents[agent_id] = info
        return info

    # ------------------------------------------------------------------
    # Status
    # ------------------------------------------------------------------

    def get_status(self, agent_id: str) -> dict[str, Any]:
        """Return the current status dict for a single agent."""
        if agent_id not in self._agents:
            raise KeyError(f"Agent '{agent_id}' is not registered.")
        agent = self._agents[agent_id]
        return {
            "agent_id": agent.agent_id,
            "status": agent.status,
            "registered_at": agent.registered_at,
            "metadata": agent.metadata,
        }

    # ------------------------------------------------------------------
    # Metrics (aggregated view)
    # ------------------------------------------------------------------

    def get_metrics(self) -> dict[str, Any]:
        """Return high-level fleet metrics."""
        total = len(self._agents)
        statuses: dict[str, int] = {}
        for agent in self._agents.values():
            statuses[agent.status] = statuses.get(agent.status, 0) + 1
        return {
            "total_agents": total,
            "status_breakdown": statuses,
            "agents": list(self._agents.keys()),
        }

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------

    def generate_report(self) -> str:
        """Generate a plain-text fleet summary report."""
        lines: list[str] = []
        lines.append("=== Agent Fleet Report ===")
        lines.append(f"Total agents: {len(self._agents)}")
        lines.append("")
        for agent in self._agents.values():
            lines.append(f"  [{agent.status.upper()}] {agent.agent_id}")
            if agent.metadata:
                for k, v in agent.metadata.items():
                    lines.append(f"    {k}: {v}")
        lines.append("")
        lines.append("=== End of Report ===")
        return "\n".join(lines)
