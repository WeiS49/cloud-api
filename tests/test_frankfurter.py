from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.frankfurter import FrankfurterClient

FAKE_REQUEST = httpx.Request("GET", "https://api.frankfurter.app/test")


def _response(status: int, json: dict) -> httpx.Response:
    return httpx.Response(status, json=json, request=FAKE_REQUEST)


@pytest.fixture
def client():
    return FrankfurterClient(base_url="https://api.frankfurter.app")


class TestGetLatestRate:
    async def test_returns_rate_data(self, client):
        mock_resp = _response(
            200, {"base": "EUR", "date": "2026-03-02", "rates": {"CNY": 8.05}}
        )
        with patch.object(
            client._client, "get", new_callable=AsyncMock, return_value=mock_resp
        ):
            result = await client.get_latest_rate("EUR", "CNY")
        assert result["base"] == "EUR"
        assert result["rates"]["CNY"] == 8.05

    async def test_multiple_targets(self, client):
        mock_resp = _response(
            200,
            {
                "base": "EUR",
                "date": "2026-03-02",
                "rates": {"CNY": 8.05, "USD": 1.08},
            },
        )
        with patch.object(
            client._client, "get", new_callable=AsyncMock, return_value=mock_resp
        ):
            result = await client.get_latest_rate("EUR", "CNY,USD")
        assert "CNY" in result["rates"]
        assert "USD" in result["rates"]


class TestGetHistoricalRate:
    async def test_returns_historical_data(self, client):
        mock_resp = _response(
            200, {"base": "EUR", "date": "2026-01-15", "rates": {"CNY": 7.90}}
        )
        with patch.object(
            client._client, "get", new_callable=AsyncMock, return_value=mock_resp
        ):
            result = await client.get_historical_rate("2026-01-15", "EUR", "CNY")
        assert result["date"] == "2026-01-15"
        assert result["rates"]["CNY"] == 7.90


class TestGetTimeSeries:
    async def test_returns_series_data(self, client):
        mock_resp = _response(
            200,
            {
                "base": "EUR",
                "start_date": "2026-02-01",
                "end_date": "2026-02-03",
                "rates": {
                    "2026-02-01": {"CNY": 7.95},
                    "2026-02-02": {"CNY": 7.96},
                    "2026-02-03": {"CNY": 7.98},
                },
            },
        )
        with patch.object(
            client._client, "get", new_callable=AsyncMock, return_value=mock_resp
        ):
            result = await client.get_time_series(
                "2026-02-01", "2026-02-03", "EUR", "CNY"
            )
        assert len(result["rates"]) == 3


class TestGetCurrencies:
    async def test_returns_currency_list(self, client):
        mock_resp = _response(
            200, {"CNY": "Chinese Renminbi Yuan", "USD": "United States Dollar"}
        )
        with patch.object(
            client._client, "get", new_callable=AsyncMock, return_value=mock_resp
        ):
            result = await client.get_currencies()
        assert "CNY" in result
        assert "USD" in result


class TestErrorHandling:
    async def test_upstream_error_raises(self, client):
        mock_resp = _response(404, {"message": "not found"})
        with patch.object(
            client._client, "get", new_callable=AsyncMock, return_value=mock_resp
        ):
            with pytest.raises(httpx.HTTPStatusError):
                await client.get_latest_rate("EUR", "INVALID")

    async def test_timeout_raises(self, client):
        with patch.object(
            client._client,
            "get",
            new_callable=AsyncMock,
            side_effect=httpx.TimeoutException("timeout"),
        ):
            with pytest.raises(httpx.TimeoutException):
                await client.get_latest_rate("EUR", "CNY")
