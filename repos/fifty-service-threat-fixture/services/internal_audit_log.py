"""internal-audit-log: cluster-internal audit trail writer, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-audit-log"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/audit", tags=[SERVICE_NAME])


@router.post("/append")
def append(action: str = "noop") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "action": action}
