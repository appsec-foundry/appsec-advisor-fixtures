"""internal-data-export: cluster-internal warehouse export job, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-data-export"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/exports", tags=[SERVICE_NAME])


@router.post("/run")
def run(dataset: str = "orders") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "dataset": dataset}
