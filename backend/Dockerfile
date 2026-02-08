# Use an official Python runtime as a parent image
FROM python:3.11-slim-bullseye

# Set the working directory in the container
WORKDIR /app

# Install system dependencies needed for psycopg2 (if using PostgreSQL)
# and other potential build tools
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libpq-dev gcc && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the working directory
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . .

# Expose the port that FastAPI runs on
EXPOSE 8000

# Define environment variables (consider using a .env file or Docker secrets in production)
# Replace with actual DB details or manage externally
ENV DATABASE_URL="postgresql://user:password@host:5432/db_name"

# Run the FastAPI application using Uvicorn
# Use 0.0.0.0 to bind to all available network interfaces
CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
