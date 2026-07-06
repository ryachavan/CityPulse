"""
Hotspot detection and Gemini-powered insight generation.
"""

import os
import math
from datetime import datetime, timedelta, timezone

import google.generativeai as genai

# Hotspot detection parameters
HOTSPOT_MIN_COUNT = 3        # Minimum complaints to flag a hotspot
HOTSPOT_RADIUS_M = 500       # Radius in meters for clustering
HOTSPOT_WINDOW_H = 24        # Time window in hours


def _haversine(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Haversine distance in meters between two coordinates."""
    R = 6_371_000  # Earth radius in meters
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def detect_hotspots(complaints: list[dict]) -> list[dict]:
    """
    Group same-category complaints within HOTSPOT_RADIUS_M in the
    last HOTSPOT_WINDOW_H hours and return groups of HOTSPOT_MIN_COUNT+.

    Each hotspot dict: {category, count, center_lat, center_lng, complaint_ids,
                        avg_temp, avg_aqi}
    """
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=HOTSPOT_WINDOW_H)
    recent = []
    for c in complaints:
        try:
            ts = datetime.fromisoformat(c["timestamp"]).replace(tzinfo=None)
        except (ValueError, TypeError):
            continue
        if ts >= cutoff:
            recent.append(c)

    # Group by category
    by_category: dict[str, list[dict]] = {}
    for c in recent:
        by_category.setdefault(c["category"], []).append(c)

    hotspots = []
    for category, items in by_category.items():
        # Simple greedy clustering
        used = set()
        for i, anchor in enumerate(items):
            if i in used:
                continue
            cluster = [anchor]
            cluster_ids = {anchor["id"]}
            used.add(i)
            for j, other in enumerate(items):
                if j in used:
                    continue
                dist = _haversine(anchor["lat"], anchor["lng"], other["lat"], other["lng"])
                if dist <= HOTSPOT_RADIUS_M:
                    cluster.append(other)
                    cluster_ids.add(other["id"])
                    used.add(j)

            if len(cluster) >= HOTSPOT_MIN_COUNT:
                center_lat = sum(c["lat"] for c in cluster) / len(cluster)
                center_lng = sum(c["lng"] for c in cluster) / len(cluster)
                temps = [c.get("temperature") for c in cluster if c.get("temperature") is not None]
                aqis = [c.get("aqi") for c in cluster if c.get("aqi") is not None]
                hotspots.append({
                    "category": category,
                    "count": len(cluster),
                    "center_lat": center_lat,
                    "center_lng": center_lng,
                    "complaint_ids": sorted(cluster_ids),
                    "avg_temp": round(sum(temps) / len(temps), 1) if temps else None,
                    "avg_aqi": round(sum(aqis) / len(aqis), 1) if aqis else None,
                })

    return hotspots


def generate_insight(hotspot: dict) -> str:
    """
    Generate a plain-English recommendation for a hotspot using Gemini.
    Falls back to a template sentence if the API key is missing.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return _fallback_insight(hotspot)

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')
    system_instruction = (
        "You are a civic operations analyst. Given a complaint hotspot, "
        "write ONE short, actionable recommendation (1-2 sentences) for city officials. "
        "Reference the category, complaint count, and environmental conditions."
    )

    prompt = (
        f"{system_instruction}\n\n"
        f"Hotspot detected: {hotspot['count']} '{hotspot['category']}' complaints "
        f"clustered around ({hotspot['center_lat']:.4f}, {hotspot['center_lng']:.4f}). "
    )
    if hotspot.get("avg_temp") is not None:
        prompt += f"Average temperature: {hotspot['avg_temp']}°C. "
    if hotspot.get("avg_aqi") is not None:
        prompt += f"Average AQI (PM2.5): {hotspot['avg_aqi']}. "

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        return _fallback_insight(hotspot)


def _fallback_insight(hotspot: dict) -> str:
    """Template-based insight when Gemini is unavailable."""
    return (
        f"⚠️ {hotspot['count']} '{hotspot['category']}' complaints detected in a "
        f"500m radius. Immediate inspection recommended."
    )
