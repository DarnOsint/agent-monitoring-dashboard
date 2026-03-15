## 💖 Support This Project — Donations Keep It Free!

Built for the developer and AI agent community. If this saved you hours of work, please consider donating:

- **Bitcoin (BTC):** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **Solana (SOL):** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

Every contribution keeps this project free and actively maintained. Thank you! 🙏

---

# Agent Monitoring Dashboard

A real-time monitoring dashboard for AI agent fleets. Track performance, errors, costs, and health across all your agents from a single interface.

## Features

- **Real-Time Metrics Collection** — Record latency, token usage, costs, and errors per agent in real time.
- **Fleet Health Monitoring** — Heartbeat tracking, uptime calculations, and agent availability checks.
- **Configurable Alerts** — Define rules for latency spikes, error rate thresholds, cost overruns, and more.
- **Comprehensive Reporting** — Generate daily/weekly reports with cost breakdowns, exportable to HTML or JSON.
- **Dashboard Overview** — Register agents, query live status, and pull aggregated fleet metrics.

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

```python
from agent_monitoring import Dashboard, MetricsCollector, HealthChecker

# Set up the dashboard
dashboard = Dashboard()
dashboard.register_agent("agent-1", metadata={"model": "gpt-4", "region": "us-east"})

# Collect metrics
collector = MetricsCollector()
collector.record_latency("agent-1", 0.45)
collector.record_tokens("agent-1", prompt_tokens=120, completion_tokens=80)
collector.record_cost("agent-1", 0.0032)

# Check health
health = HealthChecker()
health.heartbeat("agent-1")
print(health.get_uptime("agent-1"))
```

See the `examples/` directory for more usage patterns.

## Project Structure

```
agent_monitoring/
├── __init__.py        # Package exports
├── dashboard.py       # Central dashboard controller
├── collector.py       # Metrics collection engine
├── alerts.py          # Alert rules and notifications
├── health.py          # Agent health and uptime tracking
└── reporter.py        # Report generation (HTML/JSON)
examples/
├── monitor_agents.py  # Basic monitoring example
└── setup_alerts.py    # Alert configuration example
```

## License

MIT License. See [LICENSE](LICENSE) for details.
