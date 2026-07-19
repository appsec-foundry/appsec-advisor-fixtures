"""internal-currency-sync: cluster-internal exchange rate sync job, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-currency-sync"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/currency", tags=[SERVICE_NAME])


@router.post("/sync")
def sync(pair: str = "EURUSD") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "pair": pair}
