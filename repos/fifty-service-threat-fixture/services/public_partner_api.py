"""public-partner-api: internet-facing API consumed by external partner systems."""
from fastapi import APIRouter

SERVICE_NAME = "public-partner-api"
EXPOSURE = "external"
router = APIRouter(prefix="/public/partner", tags=[SERVICE_NAME])


@router.get("/accounts/{partner_id}")
def partner_account(partner_id: str) -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "partner": partner_id}
