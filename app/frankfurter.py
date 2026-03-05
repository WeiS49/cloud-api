import httpx


class FrankfurterClient:
    """Async client for the Frankfurter exchange rate API (ECB data)."""

    def __init__(self, base_url: str, timeout: float = 10.0):
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout)

    async def close(self):
        await self._client.aclose()

    async def get_latest_rate(self, base: str, target: str) -> dict:
        """Get today's exchange rate. target can be comma-separated (e.g. 'CNY,USD')."""
        resp = await self._client.get("/latest", params={"from": base, "to": target})
        resp.raise_for_status()
        return resp.json()

    async def get_historical_rate(self, date: str, base: str, target: str) -> dict:
        """Get rate for a specific date (YYYY-MM-DD)."""
        resp = await self._client.get(f"/{date}", params={"from": base, "to": target})
        resp.raise_for_status()
        return resp.json()

    async def get_time_series(
        self, start: str, end: str, base: str, target: str
    ) -> dict:
        """Get daily rates for a date range."""
        resp = await self._client.get(
            f"/{start}..{end}", params={"from": base, "to": target}
        )
        resp.raise_for_status()
        return resp.json()

    async def get_currencies(self) -> dict:
        """Get all supported currencies."""
        resp = await self._client.get("/currencies")
        resp.raise_for_status()
        return resp.json()
