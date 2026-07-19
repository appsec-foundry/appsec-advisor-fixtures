"""internal-trace-aggregator: cluster-internal distributed trace aggregator, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-trace-aggregator"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/traces", tags=[SERVICE_NAME])


@router.post("/ingest")
def ingest(trace_id: str = "tr-1") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "trace": trace_id}
