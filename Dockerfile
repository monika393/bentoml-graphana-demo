# Dockerfile for Stock Research Service
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Install BentoML
RUN pip install bentoml

# Expose port
EXPOSE 3000

# Start the service
CMD ["bentoml", "serve", "service:StockResearchService", "--host", "0.0.0.0", "--port", "3000"] 