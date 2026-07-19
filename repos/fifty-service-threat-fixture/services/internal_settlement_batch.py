"""internal-settlement-batch: cluster-internal nightly settlement batch, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-settlement-batch"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/settlement", tags=[SERVICE_NAME])


@router.post("/run")
def run(batch_id: str = "b-1") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "batch": batch_id}
