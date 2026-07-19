"""public-auth: internet-facing authentication service issuing session bearer tokens."""
from fastapi import APIRouter

SERVICE_NAME = "public-auth"
EXPOSURE = "external"
router = APIRouter(prefix="/public/auth", tags=[SERVICE_NAME])


@router.post("/login")
def login(username: str, password: str) -> dict[str, str]:
    return {"service": SERVICE_NAME, "subject": username, "token_type": "Bearer"}


@router.post("/logout")
def logout() -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE}
