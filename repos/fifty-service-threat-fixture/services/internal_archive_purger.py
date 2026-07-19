"""internal-archive-purger: cluster-internal retention cron purging archives, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-archive-purger"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/archives", tags=[SERVICE_NAME])


@router.post("/purge")
def purge(older_than: str = "2099-01-01") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "olderThan": older_than}
