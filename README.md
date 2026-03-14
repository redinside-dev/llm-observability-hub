# llm-observability-hub

Lightweight observability for LLM applications. Ingest traces, detect anomalies (cost spikes, high latency, errors), and view incidents via REST API or CLI dashboard.

## Setup

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
```

## Usage

```bash
# Send a trace
curl -X POST http://localhost:8000/traces \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-4o","prompt_tokens":500,"completion_tokens":200,"latency_ms":1200,"cost_usd":0.0055}'

# View incidents (anomalies)
curl http://localhost:8000/incidents

# CLI dashboard
python ui/dashboard.py
```

## Anomaly Detection

| Anomaly | Trigger |
|---------|---------|
| `error` | status == "error" |
| `high_latency` | latency_ms > 5000 |
| `cost_spike` | cost > 2x 24h average for that model |

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/traces` | POST | Ingest a trace event |
| `/traces` | GET | Query traces (filter by model, status, min_cost) |
| `/incidents` | GET | List traces with anomalies |
| `/health` | GET | Health check |
