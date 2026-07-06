# 🏙️ CityPulse — AI-Powered Civic Complaint Intelligence

CityPulse is a local application that lets citizens report civic issues (text or photo), auto-classifies them with **Gemini AI**, enriches reports with real **weather** and **air-quality** data, detects complaint **hotspots**, and generates plain-English **AI insights** for city decision-makers.

## ✨ Features

- **AI Classification** — Gemini text + multimodal image classification into categories (Pothole, Garbage, Streetlight, Waterlogging, Water Supply, Other)
- **Environmental Enrichment** — Automatic weather (OpenWeatherMap) and air quality (OpenAQ) data attached to each complaint
- **Hotspot Detection** — Proximity-based clustering (3+ same-category complaints within 500m in 24h)
- **AI Insights** — Gemini-generated actionable recommendations for each hotspot
- **Interactive Dashboard** — Streamlit UI with map, charts, submission form, and insights panel

## 🛠️ Tech Stack

| Technology | Purpose |
|:---|:---|
| FastAPI + Uvicorn | Backend API |
| SQLite | Local database |
| Gemini (google-generativeai) | AI classification & insight generation |
| OpenWeatherMap API | Weather enrichment |
| OpenAQ API | Air quality data |
| Streamlit | Dashboard frontend |

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API keys
Create a `.env` file with your API keys:
```env
GOOGLE_API_KEY=your-gemini-key-here
OPENWEATHER_API_KEY=your-openweather-key-here
DEFAULT_LAT=17.385
DEFAULT_LNG=78.4867
```

**Get your keys:**
- Gemini API (free): https://aistudio.google.com/apikey
- OpenWeatherMap (free tier): https://openweathermap.org/api

### 3. Start the backend API
```bash
uvicorn backend.main:app --reload
```
API runs at `http://localhost:8000` with docs at `http://localhost:8000/docs`

### 4. Launch the dashboard
```bash
streamlit run dashboard/app.py
```
Dashboard opens at `http://localhost:8501`

**Optional:** Seed demo data first with `python -m backend.seed_data`

## 📁 Project Structure

```
CityPulse/
├── backend/
│   ├── main.py              # FastAPI app + endpoints
│   ├── database.py          # SQLite schema + connection
│   ├── models.py            # Pydantic models
│   ├── seed_data.py         # Demo data seeder
│   └── services/
│       ├── classifier.py    # Gemini classification
│       ├── weather.py       # OpenWeatherMap integration
│       ├── air_quality.py   # OpenAQ integration
│       └── insights.py      # Hotspot detection + AI insights
├── dashboard/
│   └── app.py               # Streamlit UI
├── uploads/                  # Complaint photos
├── .env.example
├── requirements.txt
└── README.md
```

## 🔌 API Endpoints

| Method | Path | Description |
|:---|:---|:---|
| `POST` | `/complaint` | Submit a complaint (form data + optional photo) |
| `GET` | `/complaints` | List all complaints |
| `GET` | `/insights` | Get hotspot detections with AI insights |

## 📄 License

MIT
