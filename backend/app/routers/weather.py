from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from ..services.weather import fetch_weather

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/")
async def get_weather(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
):
    try:
        return await fetch_weather(lat, lon)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))

