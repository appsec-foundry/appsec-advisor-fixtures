"""internal-queue-drainer: cluster-internal worker draining the async job queue."""
import base64
import pickle

from fastapi import APIRouter

SERVICE_NAME = "internal-queue-drainer"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/queue", tags=[SERVICE_NAME])


@router.post("/drain")
def drain(payload: str) -> dict[str, str]:
    job = pickle.loads(base64.b64decode(payload))
    return {"service": SERVICE_NAME, "job": str(job)}
