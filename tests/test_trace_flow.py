import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from core.tracing import Trace, insert_trace, get_traces, get_incidents
from core.costs import calculate_cost


def test_cost_calculation():
    cost = calculate_cost("gpt-4o", 1000, 500)
    assert cost == round((1000/1000)*0.005 + (500/1000)*0.015, 8)


def test_insert_and_query():
    trace = Trace(model="gpt-4o-test", prompt_tokens=100, completion_tokens=50, latency_ms=200, cost_usd=0.001)
    tid = insert_trace(trace)
    assert isinstance(tid, int) and tid > 0
    traces = get_traces(limit=10, model="gpt-4o-test")
    assert any(t["id"] == tid for t in traces)


def test_anomaly_high_latency():
    trace = Trace(model="gpt-4o-test", latency_ms=6000, cost_usd=0.001)
    tid = insert_trace(trace)
    incidents = get_incidents()
    incident_ids = [i["id"] for i in incidents]
    assert tid in incident_ids
