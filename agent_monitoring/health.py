"""Health checker — heartbeat tracking, uptime, and availability."""

from __future__ import annotations

import time
from typing import Any

from pydantic import BaseModel, Field


class AgentHealth(BaseModel):
    """Health state for a single agent."""

    agent_id: str
    last_heartbeat: float | None = None
    first_heartbeat: float | None = None
    heartbeat_count: int = 0
    status: str = "unknown"


class HealthChecker:
    """Monitor agent liveness via heartbeats and compute uptime."""

    def __init__(self, heartbeat_timeout: float = 60.0) -> None:
        self._agents: dict[str, AgentHealth] = {}
        self._heartbeat_timeout = heartbeat_timeout

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _ensure_agent(self, agent_id: str) -> AgentHealth:
        if agent_id not in self._agents:
            self._agents[agent_id] = AgentHealth(agent_id=agent_id)
        return self._agents[agent_id]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def heartbeat(self, agent_id: str) -> AgentHealth:
        """Record a heartbeat for *agent_id*."""
        agent = self._ensure_agent(agent_id)
        now = time.time()
        if agent.first_heartbeat is None:
            agent.first_heartbeat = now
        agent.last_heartbeat = now
        agent.heartbeat_count += 1
        agent.status = "healthy"
        return agent

    def check_agent(self, agent_id: str) -> dict[str, Any]:
        """Return the current health status for a single agent."""
        agent = self._ensure_agent(agent_id)
        now = time.time()
        if agent.last_heartbeat is None:
            agent.status = "unknown"
        elif now - agent.last_heartbeat > self._heartbeat_timeout:
            agent.status = "unhealthy"
        else:
            agent.status = "healthy"
        return {
            "agent_id": agent.agent_id,
            "status": agent.status,
            "last_heartbeat": agent.last_heartbeat,
            "heartbeat_count": agent.heartbeat_count,
        }

    def check_all(self) -> list[dict[str, Any]]:
        """Return health status for every known agent."""
        return [self.check_agent(aid) for aid in self._agents]

    def get_uptime(self, agent_id: str) -> dict[str, Any]:
        """Calculate uptime duration since the first heartbeat."""
        agent = self._ensure_agent(agent_id)
        if agent.first_heartbeat is None:
            return {"agent_id": agent_id, "uptime_seconds": 0.0, "status": "unknown"}
        uptime = time.time() - agent.first_heartbeat
        return {
            "agent_id": agent_id,
            "uptime_seconds": round(uptime, 2),
            "heartbeat_count": agent.heartbeat_count,
            "status": agent.status,
        }
