# Base Python image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install required system libraries (for async database drivers)
RUN apt-get update && apt-get install -y gcc

# Copy and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project files into the container
COPY . .

# Default command (will be overridden by Docker Compose)
CMD ["python", "init_db.py"]