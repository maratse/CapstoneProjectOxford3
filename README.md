# Bee Swarm Manager Simulation

This repository contains a FastAPI-based backend simulation for reporting and managing bee swarms.

## Key Features
- **Report Swarms:** Web endpoints to receive swarm location data.
- **Weather Verification:** Validates swarming behavior by checking if temperatures are suitable (simulated).
- **Dispatcher:** Automatically finds and assigns nearby catchers to the swarm using the Haversine distance formula.

## Deployment
This application is containerized and ready to be deployed on platforms like **DigitalOcean App Platform** or any Docker-compatible environment.

### Running Locally (Without Docker)
1. Install dependencies: `pip install -r requirements.txt`
2. Run the server: `uvicorn main:app --host 0.0.0.0 --port 8000`

### Running with Docker
1. Build the image: `docker build -t bee-swarm-manager .`
2. Run the container: `docker run -p 8000:8000 bee-swarm-manager`
