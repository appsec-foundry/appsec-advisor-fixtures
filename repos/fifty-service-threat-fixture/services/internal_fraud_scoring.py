"""internal-fraud-scoring: cluster-internal risk scoring service, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-fraud-scoring"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/fraud", tags=[SERVICE_NAME])


@router.get("/score")
def score(order_id: str = "o-1") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "order": order_id}
