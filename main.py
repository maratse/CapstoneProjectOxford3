from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uuid
import os

# Initialize the FastAPI app
app = FastAPI(title="Bee Swarm Manager API v.0.7")

class SwarmReportRequest(BaseModel):
    lat: float
    lon: float

class SwarmReportResponse(BaseModel):
    swarm_id: str
    message: str

def get_serpapi_weather(lat: float, lon: float) -> float:
    """Simulated weather logic (SerpApi disabled as requested)."""
    # Simulated logic: colder in high latitudes, comfortable temperature elsewhere
    return 5.0 if lat > 50.0 else 20.0

# HTML frontend content
html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bee Swarm Reporter</title>
</head>
<body>
    <div style="text-align: center; margin-top: 50px;">
        <h2>Report a Bee Swarm</h2>
        <p>App Version 0.7 (Simulated Weather)</p>
    </div>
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
        raise HTTPException(
            status_code=400,
            detail=f"Report rejected. Weather conditions unsuitable ({temp}C is <= 10C)."
        )

    swarm_id = f"SWARM-{str(uuid.uuid4())[:8]}"
    return SwarmReportResponse(
        swarm_id=swarm_id,
        message=f"Swarm successfully reported! Local weather is suitable ({temp}C)."
    )
