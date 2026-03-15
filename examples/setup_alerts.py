"""Example: configure alert rules and evaluate incoming metrics."""

from agent_monitoring import AlertManager


def on_alert(event) -> None:
    """Simple callback that prints the alert event."""
    print(f"ALERT  [{event.rule_name}] agent={event.agent_id} "
          f"value={event.metric_value} threshold={event.threshold}")


def main() -> None:
    manager = AlertManager()

    # Register a notification callback
    manager.register_callback(on_alert)

    # Define alert rules
    manager.add_rule(
        name="high_latency",
        metric_type="latency",
        threshold=1.0,
        comparison="gt",
        description="Fires when latency exceeds 1 second.",
    )
    manager.add_rule(
        name="cost_spike",
        metric_type="cost",
        threshold=0.01,
        comparison="gt",
        description="Fires when a single invocation costs more than $0.01.",
    )

    # Simulate incoming metrics
    metrics = [
        ("agent-1", "latency", 0.45),
        ("agent-2", "latency", 1.12),   # should trigger high_latency
        ("agent-1", "cost", 0.003),
        ("agent-3", "cost", 0.015),     # should trigger cost_spike
    ]

    for agent_id, metric_type, value in metrics:
        events = manager.check_alerts(agent_id, metric_type, value)
        for event in events:
            manager.notify(event)

    # Review alert history
    print("\n--- Alert History ---")
    for event in manager.get_history():
        print(f"  {event.rule_name}: agent={event.agent_id}, "
              f"value={event.metric_value}, notified={event.notified}")


if __name__ == "__main__":
    main()
