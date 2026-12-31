from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uuid
import requests
import os
import asyncio
from sqlalchemy import create_engine, Column, Integer, String, Float, text, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# Initialize the FastAPI app
app = FastAPI(title="Bee Swarm Manager API v1.2")

# Configure Database securely via environment variable
DB_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://doadmin:PLACEHOLDER_PASS@localhost:3306/beeswarmDB"
)
engine = create_engine(DB_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Lookup table for Swarm Status
class DBSwarmStatus(Base):
    __tablename__ = "swarm_status"
    id = Column(Integer, primary_key=True)
    description = Column(String(50))

# Lookup table for Catcher Status
class DBStatus(Base):
    __tablename__ = "catcher_status"
    status = Column(Integer, primary_key=True)
    description = Column(Text)

# Catcher model
class DBCatcher(Base):
    __tablename__ = "catchers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    email = Column(String(255), unique=True, index=True)
    lat = Column(Float)
    lon = Column(Float)
    status = Column(Integer, ForeignKey("catcher_status.status"), default=1)
    status_details = relationship("DBStatus")

# Swarm model
class DBSwarm(Base):
    __tablename__ = "swarms"
    swarm_id = Column(String(50), primary_key=True, index=True)
    lat = Column(Float)
    lon = Column(Float)
    swarm_status = Column(Integer, ForeignKey("swarm_status.id"), default=1)
    assigned_catcher_id = Column(Integer, ForeignKey("catchers.id"), default=0)
    status_details = relationship("DBSwarmStatus")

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
        temp = response.json().get("answer_box", {}).get("temperature")
        return float(temp) if temp is not None else 20.0
    except Exception:
        return 20.0

async def auto_transition_swarm_task(swarm_id: str, delay_seconds: int = 180):
    await asyncio.sleep(delay_seconds)
    db = SessionLocal()
    try:
        swarm = db.query(DBSwarm).filter(DBSwarm.swarm_id == swarm_id).first()
        if swarm and swarm.assigned_catcher_id == 0:
            swarm.swarm_status = 3
            db.commit()
            print(f"[Background Task] Swarm {swarm_id} auto-transitioned to status 3 (adminreview).")
    except Exception as e:
        print(f"[Background Task Error] {e}")
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
async def serve_web_form():
    return """<!DOCTYPE html>
<html>
<head><title>Bee Swarm Reporter</title></head>
<body style=\"font-family:sans-serif; text-align:center; margin-top:50px;\">
    <h2>\🐝 Report a Bee Swarm</h2>
    <p>App Version 1.2 (Auto-Timeout Transition Status Active)</p>
</body>
</html>"""

@app.post("/api/swarms/report", response_model=SwarmReportResponse)
async def report_swarm_endpoint(report: SwarmReportRequest, background_tasks: BackgroundTasks):
    temp = get_serpapi_weather(report.lat, report.lon)
    if temp <= 10.0:
        raise HTTPException(status_code=400, detail=f"Report rejected. Weather conditions unsuitable ({temp}C is <= 10C).")

    db = SessionLocal()
    swarm_id = f"SWARM-{str(uuid.uuid4())[:8]}"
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
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        db.close()

    background_tasks.add_task(auto_transition_swarm_task, swarm_id, 180)

    return SwarmReportResponse(
        swarm_id=swarm_id,
        message=f"Swarm successfully reported and scheduled for auto-review! Local weather is suitable ({temp}C)."
    )

@app.get("/api/statuses", response_model=list[StatusResponse])
async def get_catcher_statuses():
    db = SessionLocal()
    try:
        return db.query(DBStatus).all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        db.close()


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "message": "Bee Swarm Manager API is up and running!"}


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "message": "Bee Swarm Manager API is up and running!"}
