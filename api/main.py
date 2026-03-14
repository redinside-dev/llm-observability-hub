from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import Optional
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from core.tracing import Trace, insert_trace, get_traces, get_incidents

app = FastAPI(title="LLM Observability Hub", version="1.0.0")


class TraceIn(BaseModel):
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms: int = 0
    cost_usd: float = 0.0
    status: str = "ok"
    metadata: dict = {}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/traces", status_code=201)
def ingest_trace(body: TraceIn):
    trace = Trace(**body.model_dump())
    trace_id = insert_trace(trace)
    return {"id": trace_id, "status": "ingested"}


@app.get("/traces")
def list_traces(
    limit: int = Query(100, le=1000),
    model: Optional[str] = None,
    status: Optional[str] = None,
    min_cost: Optional[float] = None,
):
    return {"traces": get_traces(limit, model, status, min_cost)}


@app.get("/incidents")
def list_incidents():
    return {"incidents": get_incidents()}
