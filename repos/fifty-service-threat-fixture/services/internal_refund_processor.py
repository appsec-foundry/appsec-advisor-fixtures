"""internal-refund-processor: cluster-internal refund worker, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-refund-processor"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/refunds", tags=[SERVICE_NAME])


@router.post("/process")
def process(refund_id: str = "r-1") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "refund": refund_id}
