"""Tests for GET /api/v1/weather/forecast query validation."""

from __future__ import annotations

from unittest.mock import patch

from app.core.config import API_PREFIX

BASE_PARAMS = {
    "latitude": 37.7,
    "longitude": -122.4,
    "start_date": "2024-01-01",
    "end_date": "2024-01-02",
}


def test_forecast_rejects_unknown_hourly_field(client):
    with patch("app.api.routes.weather.WeatherAPI.get_weather") as mock_get:
        res = client.get(f"{API_PREFIX}/weather/forecast", params={**BASE_PARAMS, "fields": "not_a_real_field"})

    assert res.status_code == 422
    assert "not_a_real_field" in res.text
    mock_get.assert_not_called()


def test_forecast_rejects_mixed_valid_and_invalid_fields(client):
    with patch("app.api.routes.weather.WeatherAPI.get_weather") as mock_get:
        res = client.get(
            f"{API_PREFIX}/weather/forecast",
            params={**BASE_PARAMS, "fields": "temperature_2m,bogus_field"},
        )

    assert res.status_code == 422
    assert "bogus_field" in res.text
    mock_get.assert_not_called()


def test_forecast_accepts_valid_hourly_fields(client):
    with patch(
        "app.api.routes.weather.WeatherAPI.get_weather",
        return_value={"latitude": 37.7, "longitude": -122.4, "hourly": {}},
    ) as mock_get:
        res = client.get(
            f"{API_PREFIX}/weather/forecast",
            params={**BASE_PARAMS, "fields": "temperature_2m,uv_index"},
        )

    assert res.status_code == 200
    mock_get.assert_called_once_with(
        37.7,
        -122.4,
        "2024-01-01",
        "2024-01-02",
        hourly_fields=["temperature_2m", "uv_index"],
    )
