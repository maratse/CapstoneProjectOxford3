System Architecture Overview: Bee Swarm Manager

This project implements a simulated, decentralized agentic system designed to efficiently report, track, and assign bee swarms to local beekeepers (catchers).

1. System Components

Frontend (Web Interface): A lightweight HTML/JavaScript web form where the public can report the geographic coordinates (latitude and longitude) of a spotted bee swarm. It communicates with the backend via REST API calls.
Backend (FastAPI Dispatcher): The core routing application that exposes API endpoints. It acts as the MasterAgent.
Validation: It performs initial environmental checks (e.g., simulating weather API calls to ensure the temperature is >10°C, which is required for swarming behavior) before accepting a report.
Delegation: Upon a valid report, it generates a unique Swarm ID and spawns a temporary sub-agent (SwarmAgent) dedicated solely to managing that specific swarm.
Sub-Agents (SwarmAgents): Specialized agents that handle the logistics of a single swarm.
Geospatial Routing: Uses the Haversine formula to calculate distances and identify registered catchers within a specific radius (e.g., 10 km).
Two-Phase Notification:
Broadcast: Sends an anonymous alert to nearby catchers.
Assignment: Processes incoming claims and assigns the swarm to the first responder, revealing the exact location and Swarm ID in a confirmation message.
Database (DigitalOcean Managed MySQL): Persistent storage using SQLAlchemy ORM to track registered Catchers (name, email, location) and active Swarms (status, assigned catcher).

2. Deployment Pipeline

Containerization: The backend is fully containerized using a Dockerfile and requirements.txt, ensuring it runs consistently across different environments.
Version Control: The codebase is tracked via Git and pushed to a GitHub repository.
Cloud Hosting: Designed to be deployed on DigitalOcean App Platform (for seamless container hosting) connected to a DigitalOcean Managed MySQL Database cluster for secure data persistence.
