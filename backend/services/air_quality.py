"""
OpenAQ air quality lookup service.
"""

import requests

OPENAQ_URL = "https://api.openaq.org/v2/latest"


def get_air_quality(lat: float, lng: float) -> dict:
    """
    Fetch the nearest station's PM2.5 AQI value from OpenAQ.

    Returns:
        dict with key 'aqi' (float or None).
        Returns None when no nearby station has data.
    """
    try:
        resp = requests.get(
            OPENAQ_URL,
            params={
                "coordinates": f"{lat},{lng}",
                "radius": 25000,  # 25 km search radius
                "limit": 1,
                "order_by": "distance",
                "parameter": "pm25",
            },
            headers={"Accept": "application/json"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

        results = data.get("results", [])
        if not results:
            return {"aqi": None}

        measurements = results[0].get("measurements", [])
        for m in measurements:
            if m.get("parameter") == "pm25":
                return {"aqi": m.get("value")}

        return {"aqi": None}
    except Exception:
        return {"aqi": None}
