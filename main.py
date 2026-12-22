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
    <p class="subtitle">App Version 0.7 (Simulated Weather)</p>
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
            const response = await fetch('/api/swarms/report', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    lat: parseFloat(lat),
                    lon: parseFloat(lon)
                })
            });

            const data = await response.json();

            if (response.ok) {
                resultDiv.innerHTML = `✅ ${data.message}<br><small>ID: ${data.swarm_id}</small>`;
                resultDiv.className = "";
            } else {
                resultDiv.innerHTML = `❌ Error: ${data.detail || 'Failed to report swarm.'}`;
                resultDiv.className = "error";
            }
        } catch (err) {
            resultDiv.innerHTML = "❌ Network error: Could not connect to the API server.";
            resultDiv.className = "error";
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
        raise HTTPException(
            status_code=400,
            detail=f"Report rejected. Weather conditions unsuitable ({temp}C is <= 10C)."
        )

    swarm_id = f"SWARM-{str(uuid.uuid4())[:8]}"
    return SwarmReportResponse(
        swarm_id=swarm_id,
        message=f"Swarm successfully reported! Local weather is suitable ({temp}C)."
    )
