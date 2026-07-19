"""internal-backup-runner: cluster-internal cron taking database backups, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-backup-runner"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/backups", tags=[SERVICE_NAME])


@router.post("/run")
def run(dataset: str = "ledger") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "dataset": dataset}
