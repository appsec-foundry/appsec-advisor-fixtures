"""internal-payout-scheduler: cluster-internal cron scheduling payouts, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-payout-scheduler"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/payouts", tags=[SERVICE_NAME])


@router.post("/schedule")
def schedule(payout_id: str = "p-1") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "payout": payout_id}
