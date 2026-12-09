from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid

# 1. Initialize the FastAPI app
app = FastAPI(title="Bee Swarm Manager API")

# 2. Define the data structure we expect from the frontend web form
class SwarmReportRequest(BaseModel):
    lat: float
    lon: float

# 3. Define the response structure we send back to the frontend
class SwarmReportResponse(BaseModel):
    swarm_id: str
    message: str

# 4. Create the POST endpoint
@app.post("/api/swarms/report", response_model=SwarmReportResponse)
async def report_swarm_endpoint(report: SwarmReportRequest):
    """
    Receives latitude and longitude from the frontend, checks weather conditions,
    and dispatches a SwarmAgent if valid.
    """
    # STANDALONE MOCK LOGIC for deployment demonstration.
    # In a full app, you would import MasterAgent from another file here.
    
    if report.lat > 50.0:
        # If the report was rejected (e.g., weather was too cold), return an HTTP 400 error
        raise HTTPException(
            status_code=400,
            detail="Report rejected. Weather conditions unsuitable (must be > 10C)."
        )

    # Generate a mock swarm ID for the successful report
    swarm_id = f"SWARM-{str(uuid.uuid4())[:8]}"

    # If successful, return the ID and a success message
    return SwarmReportResponse(
        swarm_id=swarm_id,
        message="Swarm successfully reported and local catchers are being notified!"
    )
