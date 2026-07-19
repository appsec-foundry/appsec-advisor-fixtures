"""internal-ledger: cluster-internal double-entry ledger service, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-ledger"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/ledger", tags=[SERVICE_NAME])


@router.get("/entries")
def entries(account: str = "1001") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "account": account}
