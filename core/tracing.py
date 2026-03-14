import sqlite3
import json
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "traces.db"


def get_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS traces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            model TEXT,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            latency_ms INTEGER,
            cost_usd REAL,
            status TEXT DEFAULT 'ok',
            metadata TEXT,
            anomalies TEXT
        )
    """)
    conn.commit()
    return conn


@dataclass
class Trace:
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms: int = 0
    cost_usd: float = 0.0
    status: str = "ok"
    metadata: dict = None


def insert_trace(trace: Trace) -> int:
    conn = get_db()
    anomalies = detect_anomalies(trace, conn)
    cur = conn.execute(
        "INSERT INTO traces (ts, model, prompt_tokens, completion_tokens, latency_ms, cost_usd, status, metadata, anomalies) VALUES (?,?,?,?,?,?,?,?,?)",
        (datetime.utcnow().isoformat(), trace.model, trace.prompt_tokens, trace.completion_tokens,
         trace.latency_ms, trace.cost_usd, trace.status,
         json.dumps(trace.metadata or {}), json.dumps(anomalies))
    )
    conn.commit()
    return cur.lastrowid


def get_traces(limit=100, model=None, status=None, min_cost=None):
    conn = get_db()
    q = "SELECT * FROM traces WHERE 1=1"
    params = []
    if model:
        q += " AND model=?"; params.append(model)
    if status:
        q += " AND status=?"; params.append(status)
    if min_cost is not None:
        q += " AND cost_usd>=?"; params.append(min_cost)
    q += " ORDER BY ts DESC LIMIT ?"
    params.append(limit)
    return [dict(r) for r in conn.execute(q, params).fetchall()]


def get_incidents():
    conn = get_db()
    rows = conn.execute("SELECT * FROM traces WHERE anomalies != '[]' ORDER BY ts DESC LIMIT 50").fetchall()
    incidents = []
    for r in rows:
        d = dict(r)
        d["anomalies"] = json.loads(d["anomalies"])
        incidents.append(d)
    return incidents


def detect_anomalies(trace: Trace, conn) -> list:
    anomalies = []
    if trace.status == "error":
        anomalies.append("error")
    if trace.latency_ms > 5000:
        anomalies.append("high_latency")
    # Cost spike: >2x recent average
    rows = conn.execute("SELECT AVG(cost_usd) as avg FROM traces WHERE model=? AND ts > ?",
                        (trace.model, (datetime.utcnow() - timedelta(hours=24)).isoformat())).fetchone()
    avg_cost = rows["avg"] or 0
    if avg_cost > 0 and trace.cost_usd > avg_cost * 2:
        anomalies.append("cost_spike")
    return anomalies
