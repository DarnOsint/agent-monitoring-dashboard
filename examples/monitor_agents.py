"""Example: register agents, collect metrics, and generate a report."""

from agent_monitoring import Dashboard, MetricsCollector, HealthChecker, Reporter


def main() -> None:
    # --- Dashboard setup ---
    dashboard = Dashboard()
    dashboard.register_agent("agent-1", metadata={"model": "gpt-4", "region": "us-east"})
    dashboard.register_agent("agent-2", metadata={"model": "claude-3", "region": "eu-west"})

    # --- Collect some metrics ---
    collector = MetricsCollector()

    collector.record_latency("agent-1", 0.45)
    collector.record_tokens("agent-1", prompt_tokens=120, completion_tokens=80)
    collector.record_cost("agent-1", 0.0032)

    collector.record_latency("agent-2", 1.12)
    collector.record_tokens("agent-2", prompt_tokens=300, completion_tokens=150)
    collector.record_cost("agent-2", 0.0078)
    collector.record_error("agent-2", "Rate limit exceeded", error_type="rate_limit")

    # --- Health checks ---
    health = HealthChecker()
    health.heartbeat("agent-1")
    health.heartbeat("agent-2")

    print(health.check_agent("agent-1"))
    print(health.check_agent("agent-2"))
    print(health.get_uptime("agent-1"))

    # --- Reporting ---
    reporter = Reporter(collector)
    report = reporter.daily_report()
    print("\n--- Daily Report ---")
    print(reporter.to_json(report))

    print("\n--- Cost Breakdown ---")
    print(reporter.to_json(reporter.cost_breakdown()))

    # --- Dashboard report ---
    print("\n" + dashboard.generate_report())


if __name__ == "__main__":
    main()
