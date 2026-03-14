#!/usr/bin/env python3
"""CLI dashboard — prints ASCII summary of last 24h traces."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from core.tracing import get_traces, get_incidents


def run():
    traces = get_traces(limit=500)
    incidents = get_incidents()

    if not traces:
        print("No traces yet. Send some via POST /traces")
        return

    # Group by model
    by_model = {}
    for t in traces:
        m = t["model"] or "unknown"
        if m not in by_model:
            by_model[m] = {"count": 0, "cost": 0.0, "errors": 0, "latency_sum": 0}
        by_model[m]["count"] += 1
        by_model[m]["cost"] += t["cost_usd"] or 0
        by_model[m]["latency_sum"] += t["latency_ms"] or 0
        if t["status"] == "error":
            by_model[m]["errors"] += 1

    print(f"\n{'='*65}")
    print(f"  LLM Observability Hub — Last {len(traces)} traces")
    print(f"{'='*65}")
    print(f"  {'Model':<35} {'Reqs':>5} {'Cost':>8} {'Errors':>7} {'Avg ms':>7}")
    print(f"  {'-'*60}")
    for model, s in sorted(by_model.items(), key=lambda x: -x[1]["cost"]):
        avg_ms = s["latency_sum"] // s["count"] if s["count"] else 0
        print(f"  {model:<35} {s['count']:>5} ${s['cost']:>7.5f} {s['errors']:>7} {avg_ms:>6}ms")
    print(f"\n  Incidents: {len(incidents)}")
    for inc in incidents[:5]:
        print(f"    ⚠ {inc['ts'][:19]} {inc['model']} — {inc['anomalies']}")
    print()


if __name__ == "__main__":
    run()
