# Use an official lightweight Python image
FROM python:3.10-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install the Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your application code into the container
# (Assuming your FastAPI app is in a file named main.py)
COPY . .

# Expose port 8000 for the app to be accessible
EXPOSE 8000

# Command to run the FastAPI application using Uvicorn
# Adjust 'main:app' if your Python file is named differently or the app instance has a different name
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
