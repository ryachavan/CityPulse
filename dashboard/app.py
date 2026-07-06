"""
CityPulse Streamlit Dashboard — complaint submission, map, charts, and AI insights.
"""

import os

import requests
import streamlit as st
import pandas as pd

def get_api_base() -> str:
    """Read the backend URL from Streamlit secrets or environment variables."""
    try:
        if "API_BASE" in st.secrets:
            return st.secrets["API_BASE"]
    except Exception:
        pass

    return os.getenv("API_BASE", "http://localhost:8000")


API_BASE = get_api_base()

st.set_page_config(
    page_title="CityPulse — Civic Intelligence",
    page_icon="🏙️",
    layout="wide",
)

# ---------- Modern Ocean Theme CSS ----------
st.markdown(
    """
    <style>
    :root {
        --primary: #1f77b4;
        --secondary: #0d5a8f;
        --accent: #00d9ff;
        --light-bg: #0f1419;
        --card-bg: rgba(31, 119, 180, 0.08);
        --text-primary: #f0f0f0;
        --text-secondary: #b0b0b0;
        --border: rgba(31, 119, 180, 0.2);
    }
    .stApp {
        background: linear-gradient(135deg, #0f1419 0%, #1a2a3a 50%, #0d2838 100%);
        color: var(--text-primary);
    }
    .insight-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 10px;
        backdrop-filter: blur(8px);
    }
    .insight-card h4 {
        margin: 0 0 6px 0;
        color: var(--accent);
        font-size: 0.95em;
        font-weight: 600;
    }
    .insight-card p {
        margin: 0;
        color: var(--text-secondary);
        font-size: 0.9em;
        line-height: 1.4;
    }
    .metric-card {
        background: linear-gradient(135deg, rgba(31, 119, 180, 0.15), rgba(0, 217, 255, 0.05));
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 18px;
        text-align: center;
    }
    .metric-card h2 {
        margin: 0;
        font-size: 2.2em;
        color: var(--accent);
        font-weight: 700;
    }
    .metric-card p {
        margin: 4px 0 0;
        color: var(--text-secondary);
        font-size: 0.85em;
    }
    [data-testid="stButton"] > button {
        background: linear-gradient(90deg, var(--primary), var(--secondary)) !important;
        color: white !important;
        border: none !important;
        font-weight: 600 !important;
        padding: 10px 20px !important;
        border-radius: 6px !important;
    }
    [data-testid="stButton"] > button:hover {
        background: linear-gradient(90deg, var(--secondary), var(--primary)) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Helper functions ----------

@st.cache_data(ttl=10)
def fetch_complaints() -> list[dict]:
    """Fetch all complaints from the backend."""
    try:
        resp = requests.get(f"{API_BASE}/complaints", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return []


@st.cache_data(ttl=30)
def fetch_insights() -> dict:
    """Fetch hotspot insights from the backend."""
    try:
        resp = requests.get(f"{API_BASE}/insights", timeout=15)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return {"hotspots": []}


# ---------- Header ----------
st.markdown("# 🏙️ CityPulse")
st.markdown("**AI-Powered Civic Complaint Intelligence**")
st.divider()

# ---------- Insights Panel ----------
insights = fetch_insights()
hotspots = insights.get("hotspots", [])

if hotspots:
    st.markdown("### 🔥 Active Hotspots")
    for hs in hotspots:
        st.markdown(
            f"""
            <div class="insight-card">
                <h4>📍 {hs['category']} — {hs['count']} complaints</h4>
                <p>{hs.get('insight', 'Generating insight...')}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.divider()

# ---------- Metrics ----------
complaints = fetch_complaints()
total = len(complaints)

categories = {}
for c in complaints:
    categories[c["category"]] = categories.get(c["category"], 0) + 1
top_category = max(categories, key=categories.get) if categories else "—"

cols = st.columns(3)
with cols[0]:
    st.markdown(
        f'<div class="metric-card"><h2>{total}</h2><p>Total Complaints</p></div>',
        unsafe_allow_html=True,
    )
with cols[1]:
    st.markdown(
        f'<div class="metric-card"><h2>{len(hotspots)}</h2><p>Active Hotspots</p></div>',
        unsafe_allow_html=True,
    )
with cols[2]:
    st.markdown(
        f'<div class="metric-card"><h2>{top_category}</h2><p>Top Category</p></div>',
        unsafe_allow_html=True,
    )

st.divider()

# ---------- Two-column layout: Map + Chart ----------
col_map, col_chart = st.columns([3, 2])

with col_map:
    st.markdown("### 🗺️ Complaint Map")
    if complaints:
        df = pd.DataFrame(complaints)
        df = df.rename(columns={"lat": "latitude", "lng": "longitude"})
        st.map(df[["latitude", "longitude"]])
    else:
        st.info("No complaints to display on the map.")

with col_chart:
    st.markdown("### 📊 Complaints by Category")
    if categories:
        chart_df = pd.DataFrame(
            {"Category": list(categories.keys()), "Count": list(categories.values())}
        )
        chart_df = chart_df.sort_values("Count", ascending=True)
        st.bar_chart(chart_df.set_index("Category"))
    else:
        st.info("No data to chart yet.")

st.divider()

# ---------- Complaint Submission Form ----------
st.markdown("### 📝 Submit a Complaint")
with st.form("complaint_form", clear_on_submit=True):
    form_cols = st.columns(2)
    with form_cols[0]:
        comp_text = st.text_area(
            "Describe the issue",
            placeholder="e.g. Large pothole on MG Road causing traffic problems",
        )
        comp_lat = st.number_input("Latitude", value=17.385, format="%.6f")
    with form_cols[1]:
        comp_photo = st.file_uploader(
            "Upload a photo (optional)", type=["jpg", "jpeg", "png", "webp"]
        )
        comp_lng = st.number_input("Longitude", value=78.4867, format="%.6f")

    submitted = st.form_submit_button("🚀 Submit Complaint", use_container_width=True)

    if submitted:
        if not comp_text and not comp_photo:
            st.warning("Please provide a text description or upload a photo.")
        else:
            files = {}
            if comp_photo:
                files["photo"] = (comp_photo.name, comp_photo.getvalue(), comp_photo.type)

            try:
                resp = requests.post(
                    f"{API_BASE}/complaint",
                    data={"text": comp_text or "", "lat": comp_lat, "lng": comp_lng},
                    files=files if files else None,
                    timeout=30,
                )
                resp.raise_for_status()
                result = resp.json()
                st.success(
                    f"✅ Complaint #{result['id']} filed as **{result['category']}**"
                )
                st.cache_data.clear()
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to the backend. Is the API server running?")
            except Exception as e:
                st.error(f"❌ Submission failed: {e}")

# ---------- Recent Complaints Table ----------
st.divider()
st.markdown("### 📋 Recent Complaints")
if complaints:
    display_df = pd.DataFrame(complaints)[
        ["id", "text", "category", "lat", "lng", "temperature", "rain_status", "aqi", "timestamp"]
    ]
    display_df.columns = [
        "ID", "Description", "Category", "Lat", "Lng", "Temp (°C)", "Rain", "AQI", "Timestamp"
    ]
    st.dataframe(display_df, width="stretch", hide_index=True)
else:
    st.info("No complaints recorded yet. Submit one above or run the seed script!")
