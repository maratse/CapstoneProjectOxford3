from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uuid

# 1. Initialize the FastAPI app
app = FastAPI(title="Bee Swarm Manager API")

# 2. Define the data structures
class SwarmReportRequest(BaseModel):
    lat: float
    lon: float

class SwarmReportResponse(BaseModel):
    swarm_id: str
    message: str

# 3. The HTML frontend code (now configured to call our actual API)
html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bee Swarm Reporter</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f4f9; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .container { background-color: #fff; padding: 30px; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); width: 350px; text-align: center; }
        h2 { color: #d35400; margin-bottom: 20px; }
        .form-group { margin-bottom: 15px; text-align: left; }
        label { display: block; margin-bottom: 5px; font-weight: bold; color: #333; }
        input[type="number"] { width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; }
        button { background-color: #e67e22; color: white; padding: 12px 20px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; width: 100%; transition: background-color 0.3s; }
        button:hover { background-color: #d35400; }
        #result { margin-top: 20px; font-weight: bold; color: #27ae60; }
        .error { color: #c0392b !important; }
    </style>
</head>
<body>

<div class="container">
    <h2>🐝 Report a Bee Swarm</h2>
    <div class="form-group">
        <label for="lat">Latitude:</label>
        <input type="number" id="lat" step="0.0001" placeholder="e.g., 40.75" value="40.75">
    </div>
    <div class="form-group">
        <label for="lon">Longitude:</label>
        <input type="number" id="lon" step="0.0001" placeholder="e.g., -73.98" value="-73.98">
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
             resultDiv.innerHTML = "Please enter both latitude and longitude.";
             resultDiv.className = "error";
             return;
        }

        resultDiv.innerHTML = "Submitting...";
        resultDiv.className = "";

        try {
            // Call our FastAPI backend
            const response = await fetch('/api/swarms/report', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ lat: parseFloat(lat), lon: parseFloat(lon) })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                 resultDiv.innerHTML = "✅ " + data.message + "<br>ID: " + data.swarm_id;
                 resultDiv.className = "";
            } else {
                 // Show error from backend (e.g. Weather rejected)
                 resultDiv.innerHTML = "❌ " + data.detail;
                 resultDiv.className = "error";
            }
        } catch (error) {
            resultDiv.innerHTML = "❌ Error connecting to the server.";
            resultDiv.className = "error";
        }
    }
</script>

</body>
</html>
"""

# 4. Create a GET endpoint to serve the HTML form
@app.get("/", response_class=HTMLResponse)
async def serve_web_form():
    """Serves the web form at the root URL of the app."""
    return html_content

# 5. The POST endpoint for processing reports
@app.post("/api/swarms/report", response_model=SwarmReportResponse)
async def report_swarm_endpoint(report: SwarmReportRequest):
    """
    Receives latitude and longitude from the frontend form.
    """
    if report.lat > 50.0:
        raise HTTPException(
            status_code=400,
            detail="Report rejected. Weather conditions unsuitable (must be > 10C)."
        )

    # Generate a mock swarm ID for the successful report
    swarm_id = f"SWARM-{str(uuid.uuid4())[:8]}"

    return SwarmReportResponse(
        swarm_id=swarm_id,
        message="Swarm successfully reported and local catchers are being notified!"
    )
