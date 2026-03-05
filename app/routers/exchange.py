from datetime import date, timedelta

from fastapi import APIRouter, Query

from app.config import settings
from app.frankfurter import FrankfurterClient

router = APIRouter(prefix="/api")

_client: FrankfurterClient | None = None


def get_client() -> FrankfurterClient:
    global _client
    if _client is None:
        _client = FrankfurterClient(base_url=settings.frankfurter_url)
    return _client


@router.get("/rate")
async def get_rate(
    from_currency: str = Query(settings.default_base, alias="from"),
    to: str = Query(settings.default_target),
):
    data = await get_client().get_latest_rate(from_currency, to)
    rate = data["rates"][to]
    return {
        "from": data["base"],
        "to": to,
        "rate": rate,
        "date": data["date"],
    }


@router.get("/convert")
async def convert(
    amount: float = Query(..., gt=0),
    from_currency: str = Query(settings.default_base, alias="from"),
    to: str = Query(settings.default_target),
):
    data = await get_client().get_latest_rate(from_currency, to)
    rate = data["rates"][to]
    return {
        "from": data["base"],
        "to": to,
        "amount": amount,
        "result": round(amount * rate, 2),
        "rate": rate,
        "date": data["date"],
    }


@router.get("/history")
async def history(
    days: int = Query(30, ge=1, le=365),
    from_currency: str = Query(settings.default_base, alias="from"),
    to: str = Query(settings.default_target),
):
    end = date.today()
    start = end - timedelta(days=days)
    data = await get_client().get_time_series(
        start.isoformat(), end.isoformat(), from_currency, to
    )
    return {
        "from": data["base"],
        "to": to,
        "start_date": data["start_date"],
        "end_date": data["end_date"],
        "rates": data["rates"],
    }


@router.get("/currencies")
async def currencies():
    return await get_client().get_currencies()
