from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestHealth:
    def test_health_returns_ok(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestRate:
    def test_rate_default_params(self):
        mock_data = {
            "base": "EUR",
            "date": "2026-03-02",
            "rates": {"CNY": 8.05},
        }
        with patch(
            "app.routers.exchange.get_client",
            return_value=AsyncMock(get_latest_rate=AsyncMock(return_value=mock_data)),
        ):
            resp = client.get("/api/rate")
        assert resp.status_code == 200
        data = resp.json()
        assert data["from"] == "EUR"
        assert data["to"] == "CNY"
        assert data["rate"] == 8.05

    def test_rate_custom_params(self):
        mock_data = {
            "base": "USD",
            "date": "2026-03-02",
            "rates": {"GBP": 0.79},
        }
        with patch(
            "app.routers.exchange.get_client",
            return_value=AsyncMock(get_latest_rate=AsyncMock(return_value=mock_data)),
        ):
            resp = client.get("/api/rate?from=USD&to=GBP")
        assert resp.status_code == 200
        assert resp.json()["rate"] == 0.79


class TestConvert:
    def test_convert_returns_result(self):
        mock_data = {
            "base": "EUR",
            "date": "2026-03-02",
            "rates": {"CNY": 8.05},
        }
        with patch(
            "app.routers.exchange.get_client",
            return_value=AsyncMock(get_latest_rate=AsyncMock(return_value=mock_data)),
        ):
            resp = client.get("/api/convert?amount=800")
        assert resp.status_code == 200
        data = resp.json()
        assert data["amount"] == 800
        assert data["result"] == pytest.approx(6440.0, abs=0.01)
        assert data["rate"] == 8.05

    def test_convert_requires_positive_amount(self):
        resp = client.get("/api/convert?amount=-10")
        assert resp.status_code == 422


class TestHistory:
    def test_history_returns_series(self):
        mock_data = {
            "base": "EUR",
            "start_date": "2026-02-23",
            "end_date": "2026-03-02",
            "rates": {
                "2026-02-28": {"CNY": 8.00},
                "2026-03-01": {"CNY": 8.02},
                "2026-03-02": {"CNY": 8.05},
            },
        }
        with patch(
            "app.routers.exchange.get_client",
            return_value=AsyncMock(get_time_series=AsyncMock(return_value=mock_data)),
        ):
            resp = client.get("/api/history?days=7")
        assert resp.status_code == 200
        data = resp.json()
        assert data["from"] == "EUR"
        assert len(data["rates"]) == 3

    def test_history_days_capped_at_365(self):
        resp = client.get("/api/history?days=500")
        assert resp.status_code == 422


class TestCurrencies:
    def test_currencies_returns_list(self):
        mock_data = {
            "CNY": "Chinese Renminbi Yuan",
            "USD": "United States Dollar",
        }
        with patch(
            "app.routers.exchange.get_client",
            return_value=AsyncMock(get_currencies=AsyncMock(return_value=mock_data)),
        ):
            resp = client.get("/api/currencies")
        assert resp.status_code == 200
        data = resp.json()
        assert "CNY" in data
