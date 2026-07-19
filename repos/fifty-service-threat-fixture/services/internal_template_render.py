"""internal-template-render: cluster-internal message template renderer, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-template-render"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/templates", tags=[SERVICE_NAME])


@router.post("/render")
def render(template: str = "welcome") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "template": template}
