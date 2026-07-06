"""
Pydantic request/response models for CityPulse.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone


# ---------- Request Models ----------

class ComplaintCreate(BaseModel):
    """Incoming complaint payload (text + location, photo handled via form)."""
    text: Optional[str] = Field(None, description="Free-text complaint description")
    lat: float = Field(..., description="Latitude of the complaint location")
    lng: float = Field(..., description="Longitude of the complaint location")


# ---------- Response Models ----------

class ComplaintOut(BaseModel):
    """Full complaint record returned from the API."""
    id: int
    text: Optional[str] = None
    category: str
    lat: float
    lng: float
    image_path: Optional[str] = None
    temperature: Optional[float] = None
    rain_status: Optional[str] = None
    weather_description: Optional[str] = None
    aqi: Optional[float] = None
    timestamp: str


class HotspotOut(BaseModel):
    """A detected hotspot cluster."""
    category: str
    count: int
    center_lat: float
    center_lng: float
    complaint_ids: list[int]
    insight: Optional[str] = None


class InsightOut(BaseModel):
    """Response for the /insights endpoint."""
    hotspots: list[HotspotOut]
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
