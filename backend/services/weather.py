"""
OpenWeatherMap weather lookup service.
"""

import logging
import os

import requests

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
logger = logging.getLogger(__name__)


def _empty_weather() -> dict:
    return {"temperature": None, "rain_status": None, "weather_description": None}


def get_weather(lat: float, lng: float) -> dict:
    """
    Fetch current weather for a coordinate.

    Returns:
        dict with keys: temperature (°C), rain_status ('Rain'/'No Rain'),
        weather_description (e.g. 'overcast clouds').
        Returns empty values on failure.
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        logger.warning("OPENWEATHER_API_KEY is not set; weather enrichment disabled.")
        return _empty_weather()

    try:
        resp = requests.get(
            OPENWEATHER_URL,
            params={
                "lat": lat,
                "lon": lng,
                "appid": api_key,
                "units": "metric",
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

        main = data.get("main", {})
        weather = data.get("weather", [{}])[0]
        rain = data.get("rain")

        return {
            "temperature": main.get("temp"),
            "rain_status": "Rain" if rain else "No Rain",
            "weather_description": weather.get("description", ""),
        }
    except requests.RequestException as exc:
        logger.warning("OpenWeather request failed for (%s, %s): %s", lat, lng, exc)
        return _empty_weather()
    except Exception as exc:
        logger.exception("Unexpected OpenWeather failure for (%s, %s): %s", lat, lng, exc)
        return _empty_weather()
