from typing import Annotated

from fastapi import APIRouter, Depends

from booking.config import Settings, get_settings

router = APIRouter(tags=["system"])


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/version")
async def version(settings: Annotated[Settings, Depends(get_settings)]):
    return {"version": settings.app_version, "environment": settings.environment}
