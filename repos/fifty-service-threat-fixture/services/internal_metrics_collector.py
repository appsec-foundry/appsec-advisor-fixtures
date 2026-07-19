"""internal-metrics-collector: cluster-internal metrics scraper, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-metrics-collector"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/metrics", tags=[SERVICE_NAME])


@router.get("/scrape")
def scrape(target: str = "internal-ledger") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "target": target}
