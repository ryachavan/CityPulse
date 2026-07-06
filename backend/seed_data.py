"""
Seed the CityPulse database with realistic sample complaints for demo purposes.

Usage:
    python -m backend.seed_data
"""

import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

# Load environment
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from backend.database import init_db, get_connection

# Default demo location — Hyderabad, India (override via .env)
DEFAULT_LAT = float(os.getenv("DEFAULT_LAT", "17.385"))
DEFAULT_LNG = float(os.getenv("DEFAULT_LNG", "78.4867"))


def _offset(base: float, delta: float) -> float:
    """Add a small offset to a coordinate."""
    return round(base + delta, 6)


SEED_COMPLAINTS = [
    # Pothole cluster — 3 near the same spot (should form a hotspot)
    {
        "text": "Large pothole on main road near Ameerpet metro station, causing traffic jams",
        "category": "Pothole",
        "lat": _offset(DEFAULT_LAT, 0.001),
        "lng": _offset(DEFAULT_LNG, 0.001),
        "hours_ago": 2,
    },
    {
        "text": "Deep pothole at the intersection of Road No. 1 and Road No. 2",
        "category": "Pothole",
        "lat": _offset(DEFAULT_LAT, 0.0015),
        "lng": _offset(DEFAULT_LNG, 0.0012),
        "hours_ago": 5,
    },
    {
        "text": "Multiple potholes on the stretch between Ameerpet and SR Nagar",
        "category": "Pothole",
        "lat": _offset(DEFAULT_LAT, 0.002),
        "lng": _offset(DEFAULT_LNG, 0.0008),
        "hours_ago": 8,
    },
    # Garbage cluster — 3 near the same spot (should form a hotspot)
    {
        "text": "Garbage piled up near the community park, terrible smell",
        "category": "Garbage",
        "lat": _offset(DEFAULT_LAT, -0.003),
        "lng": _offset(DEFAULT_LNG, 0.004),
        "hours_ago": 1,
    },
    {
        "text": "Overflowing dustbins near the market, garbage on the road",
        "category": "Garbage",
        "lat": _offset(DEFAULT_LAT, -0.0035),
        "lng": _offset(DEFAULT_LNG, 0.0045),
        "hours_ago": 3,
    },
    {
        "text": "Open waste dumping near residential area, health hazard",
        "category": "Garbage",
        "lat": _offset(DEFAULT_LAT, -0.0025),
        "lng": _offset(DEFAULT_LNG, 0.0038),
        "hours_ago": 6,
    },
    # Scattered complaints (no hotspot)
    {
        "text": "Streetlight not working on MG Road for the past week",
        "category": "Streetlight",
        "lat": _offset(DEFAULT_LAT, 0.01),
        "lng": _offset(DEFAULT_LNG, -0.008),
        "hours_ago": 10,
    },
    {
        "text": "Waterlogging near underpass after last night's rain",
        "category": "Waterlogging",
        "lat": _offset(DEFAULT_LAT, -0.015),
        "lng": _offset(DEFAULT_LNG, 0.012),
        "hours_ago": 4,
    },
    {
        "text": "No water supply in Block C since yesterday morning",
        "category": "Water Supply",
        "lat": _offset(DEFAULT_LAT, 0.02),
        "lng": _offset(DEFAULT_LNG, -0.018),
        "hours_ago": 14,
    },
    {
        "text": "Broken water pipe leaking on the main road near bus stop",
        "category": "Water Supply",
        "lat": _offset(DEFAULT_LAT, 0.022),
        "lng": _offset(DEFAULT_LNG, -0.017),
        "hours_ago": 12,
    },
]


def seed():
    """Insert seed complaints into the database."""
    init_db()
    conn = get_connection()
    try:
        # Check if already seeded
        count = conn.execute("SELECT COUNT(*) FROM complaints").fetchone()[0]
        if count > 0:
            print(f"Database already has {count} complaints. Skipping seed.")
            return

        now = datetime.now(timezone.utc)
        for c in SEED_COMPLAINTS:
            ts = (now - timedelta(hours=c["hours_ago"])).isoformat()
            conn.execute(
                """
                INSERT INTO complaints
                    (text, category, lat, lng, image_path, temperature,
                     rain_status, weather_description, aqi, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    c["text"],
                    c["category"],
                    c["lat"],
                    c["lng"],
                    None,       # no image for seed data
                    32.5,       # sample temperature (°C)
                    "No Rain",  # sample rain status
                    "haze",     # sample weather description
                    85.0,       # sample AQI
                    ts,
                ),
            )
        conn.commit()
        print(f"Seeded {len(SEED_COMPLAINTS)} sample complaints successfully.")
    finally:
        conn.close()


if __name__ == "__main__":
    seed()
