from fastapi import APIRouter, Depends, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings
from app.schemas.data import AdminVerifyRequest

router = APIRouter(prefix="/api/admin", tags=["auth"])
security = HTTPBearer(auto_error=False)


async def verify_api_key(
    credentials: HTTPAuthorizationCredentials = Security(security),
) -> str:
    if not settings.admin_api_key:
        raise HTTPException(
            status_code=500,
            detail={"error": {"code": "ADMIN_API_KEY_NOT_CONFIGURED", "message": "ADMIN_API_KEY 未配置"}},
        )
    if credentials is None or credentials.credentials != settings.admin_api_key:
        raise HTTPException(status_code=401, detail={"error": {"code": "UNAUTHORIZED", "message": "API Key 无效"}})
    return credentials.credentials


@router.post("/verify")
async def verify_key(req: AdminVerifyRequest):
    if not settings.admin_api_key:
        raise HTTPException(
            status_code=500,
            detail={"error": {"code": "ADMIN_API_KEY_NOT_CONFIGURED", "message": "ADMIN_API_KEY 未配置"}},
        )
    if req.api_key != settings.admin_api_key:
        raise HTTPException(status_code=401, detail={"error": {"code": "UNAUTHORIZED", "message": "API Key 无效"}})
    return {"status": "ok"}
