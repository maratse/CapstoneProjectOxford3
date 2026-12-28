from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uuid
import requests
import os
from sqlalchemy import create_engine, Column, Integer, String, Float, text, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from sqlalchemy.exc import OperationalError

# Initialize the FastAPI app
app = FastAPI(title="Bee Swarm Manager API v1.0")

# Configure Database - Secrets are loaded from environment variables safely!
DB_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://doadmin:PLACEHOLDER_PASS@localhost:3306/beeswarmDB"
)
try:
    engine = create_engine(DB_URL, connect_args={"connect_timeout": 5})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
except Exception as e:
    print(f"Database connection error at initialization: {e}")
    SessionLocal = None

Base = declarative_base()

# Updated database model pointing to catcher_status where 'status' is the primary key
class DBStatus(Base):
    __tablename__ = "catcher_status"

    status = Column(Integer, primary_key=True)
    description = Column(Text)

class DBCatcher(Base):
    __tablename__ = "catchers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    email = Column(String(255), unique=True, index=True)
    lat = Column(Float)
    lon = Column(Float)
    status = Column(Integer, ForeignKey("catcher_status.status"), default=1)

    status_details = relationship("DBStatus")

class DBSwarm(Base):
    __tablename__ = "swarms"

    swarm_id = Column(String(50), primary_key=True, index=True)
    lat = Column(Float)
    lon = Column(Float)
    swarm_status = Column(Integer, ForeignKey("swarm_status.id"), default=1)
    assigned_catcher_id = Column(Integer, ForeignKey("catchers.id"), default=0)

class SwarmReportRequest(BaseModel):
    lat: float
    lon: float

class SwarmReportResponse(BaseModel):
    swarm_id: str
    message: str

class StatusResponse(BaseModel):
    status: int
    description: str

    class Config:
        from_attributes = True

def get_serpapi_weather(lat: float, lon: float) -> float:
    """Fetch real weather using SerpApi. Falls back to simulated data if no API key."""
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return 5.0 if lat > 50.0 else 20.0

    try:
        params = {
            "engine": "google",
            "q": f"weather {lat},{lon} in celsius",
            "api_key": api_key
        }
        response = requests.get("https://serpapi.com/search", params=params)
        data = response.json()
        temp = data.get("answer_box", {}).get("temperature")
        if temp is not None:
            return float(temp)
        return 20.0
    except Exception as e:
        print(f"SerpApi Error: {e}")
        return 20.0

# HTML frontend content
html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bee Swarm Reporter</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f4f4f9;
            display: flex;
            justify-content: center; 
            align-items: center;
            height: 100vh;
            margin: 0;
        }
        .container {
            background-color: #fff;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            width: 350px;
            text-align: center;
        }
        h2 {
            color: #d35400;
            margin-bottom: 5px;
        }
        p.subtitle {
            color: #7f8c8d;
            font-size: 14px;
            margin-bottom: 20px;
        }
        .bee-icon {
            font-size: 48px;
            margin-bottom: 10px;
            display: inline-block;
        }
        .form-group {
            margin-bottom: 15px;
            text-align: left;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: #333;
        }
        input[type="number"] {
            width: 100%;
            padding: 10px;
            border: 1px solid #ccc;
            border-radius: 5px;
            box-sizing: border-box;
        }
        button {
            background-color: #e67e22;
            color: white;
            padding: 12px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            width: 100%;
            transition: background-color 0.3s;
            margin-top: 10px;
        }
        button:hover {
            background-color: #d35400;
        }
        #result {
            margin-top: 20px;
            font-weight: bold;
            color: #27ae60;
            word-wrap: break-word;
        }
        .error {
            color: #c0392b !important;
        } 
    </style>
</head>
<body>

<div class="container">
    <div class="bee-icon">🐝</div>
    <h2>Report a Bee Swarm</h2>
    <p class="subtitle">App Version 1.0 (New DB structure)</p>
    <div class="form-group">
        <label for="lat">Latitude:</label>
        <input type="number" id="lat" step="0.0001" value="40.75">
    </div>
    <div class="form-group">
        <label for="lon">Longitude:</label>
        <input type="number" id="lon" step="0.0001" value="-73.98">
    </div>
    <button onclick="submitReport()">Submit Report</button>
    <div id="result"></div>
</div>

<script>
    async function submitReport() {
        const lat = document.getElementById('lat').value;
        const lon = document.getElementById('lon').value;
        const resultDiv = document.getElementById('result');
        if(!lat || !lon) {
             resultDiv.innerHTML = 'Please enter coordinates.';
             resultDiv.className = 'error';
             return;
        }
        resultDiv.innerHTML = 'Submitting...';
        try {
            const r = await fetch('/api/swarms/report', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({lat: parseFloat(lat), lon: parseFloat(lon)})
            });
            const data = await r.json();
            if(r.ok) {
                resultDiv.innerHTML = '✅ ' + data.message + '<br><small>ID: ' + data.swarm_id + '</small>';
                resultDiv.className = '';
            } else {
                resultDiv.innerHTML = '❌ ' + (data.detail || 'Error');
                resultDiv.className = 'error';
            }
        } catch(e) {
            resultDiv.innerHTML = '❌ Network Error';
            resultDiv.className = 'error';
        }
    }
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def serve_web_form():
    return html_content

@app.post("/api/swarms/report", response_model=SwarmReportResponse)
async def report_swarm_endpoint(report: SwarmReportRequest):
    temp = get_serpapi_weather(report.lat, report.lon)
    if temp <= 10.0:
        raise HTTPException(status_code=400, detail=f"Report rejected. Too cold ({temp}C).")

    swarm_id = f"SWARM-{str(uuid.uuid4())[:8]}"

    if not SessionLocal:
        raise HTTPException(status_code=500, detail="Database connection unavailable.")

    db = SessionLocal()
    try:
        new_swarm = DBSwarm(
            swarm_id=swarm_id,
            lat=report.lat,
            lon=report.lon,
            swarm_status=1,
            assigned_catcher_id=0
        )
        db.add(new_swarm)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")
    finally:
        db.close()

    return SwarmReportResponse(
        swarm_id=swarm_id,
        message=f"Swarm reported and saved to DB! Local weather {temp}C."
    )

@app.get("/api/statuses", response_model=list[StatusResponse])
async def get_catcher_statuses():
    if not SessionLocal:
        raise HTTPException(status_code=500, detail="Database connection unavailable.")
    db = SessionLocal()
    try:
        return db.query(DBStatus).all() 
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

# Live Trigger Comment to kick-start DigitalOcean App Platform Build
