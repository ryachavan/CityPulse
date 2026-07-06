"""
CityPulse FastAPI application — complaint submission, listing, and insights.
"""

import os
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from backend.database import init_db, get_connection
from backend.models import ComplaintOut, InsightOut, HotspotOut
from backend.services.classifier import classify_text, classify_with_image
from backend.services.weather import get_weather
from backend.services.air_quality import get_air_quality
from backend.services.insights import detect_hotspots, generate_insight

# Load .env from project root
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize the database on startup."""
    init_db()
    yield


app = FastAPI(
    title="CityPulse API",
    description="AI-powered civic complaint intelligence platform",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow Streamlit and local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded images
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


# ---------- Endpoints ----------


@app.post("/complaint", response_model=ComplaintOut)
async def create_complaint(
    lat: float = Form(...),
    lng: float = Form(...),
    text: str = Form(None),
    photo: UploadFile = File(None),
):
    """
    Submit a new civic complaint.

    - Classifies via Gemini (text-only or multimodal if photo provided).
    - Enriches with weather and air-quality data.
    - Stores in the database.
    """
    # 1. Handle optional photo upload
    image_path: str | None = None
    if photo and photo.filename:
        ext = Path(photo.filename).suffix or ".jpg"
        filename = f"{uuid.uuid4().hex}{ext}"
        save_path = UPLOAD_DIR / filename
        with open(save_path, "wb") as f:
            shutil.copyfileobj(photo.file, f)
        image_path = str(save_path)

    # 2. Classify
    try:
        if image_path:
            category = classify_with_image(text or "", image_path)
        elif text:
            category = classify_text(text)
        else:
            category = "Other"
    except Exception:
        category = "Other"

    # 3. Enrich with weather + AQI
    weather = get_weather(lat, lng)
    aq = get_air_quality(lat, lng)

    # 4. Insert into DB
    timestamp = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO complaints
                (text, category, lat, lng, image_path, temperature, rain_status,
                 weather_description, aqi, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                text,
                category,
                lat,
                lng,
                image_path,
                weather["temperature"],
                weather["rain_status"],
                weather["weather_description"],
                aq["aqi"],
                timestamp,
            ),
        )
        conn.commit()
        complaint_id = cursor.lastrowid
    finally:
        conn.close()

    return ComplaintOut(
        id=complaint_id,
        text=text,
        category=category,
        lat=lat,
        lng=lng,
        image_path=image_path,
        temperature=weather["temperature"],
        rain_status=weather["rain_status"],
        weather_description=weather["weather_description"],
        aqi=aq["aqi"],
        timestamp=timestamp,
    )


@app.get("/complaints", response_model=list[ComplaintOut])
async def list_complaints():
    """Return all complaints, newest first."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM complaints ORDER BY id DESC"
        ).fetchall()
        return [ComplaintOut(**dict(row)) for row in rows]
    finally:
        conn.close()


@app.get("/insights", response_model=InsightOut)
async def get_insights():
    """Detect hotspots and return AI-generated insights."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM complaints").fetchall()
        complaints = [dict(row) for row in rows]
    finally:
        conn.close()

    hotspots_raw = detect_hotspots(complaints)

    hotspots_out = []
    for hs in hotspots_raw:
        insight_text = generate_insight(hs)
        hotspots_out.append(
            HotspotOut(
                category=hs["category"],
                count=hs["count"],
                center_lat=hs["center_lat"],
                center_lng=hs["center_lng"],
                complaint_ids=hs["complaint_ids"],
                insight=insight_text,
            )
        )

    return InsightOut(hotspots=hotspots_out)
