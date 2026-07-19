"""public-docs-portal: internet-facing developer documentation portal."""
from fastapi import APIRouter

SERVICE_NAME = "public-docs-portal"
EXPOSURE = "external"
router = APIRouter(prefix="/public/docs", tags=[SERVICE_NAME])


@router.get("/pages/{slug}")
def page(slug: str) -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "slug": slug}
