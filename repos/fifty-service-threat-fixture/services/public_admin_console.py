"""public-admin-console: internet-facing operator console for tenant administration."""
from fastapi import APIRouter

SERVICE_NAME = "public-admin-console"
EXPOSURE = "external"
TENANTS = {"t-1001": "acme", "t-1002": "globex"}
router = APIRouter(prefix="/public/admin", tags=[SERVICE_NAME])


@router.get("/tenants")
def list_tenants() -> dict[str, object]:
    return {"service": SERVICE_NAME, "tenants": TENANTS}


@router.post("/tenants/{tenant_id}/disable")
def disable_tenant(tenant_id: str) -> dict[str, str]:
    TENANTS.pop(tenant_id, None)
    return {"service": SERVICE_NAME, "disabled": tenant_id}
