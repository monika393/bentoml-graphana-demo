#!/bin/bash

# Stock Research Service Monitoring Startup Script
# Based on BentoML monitoring best practices

set -e

echo "Starting Stock Research Service with Prometheus and Grafana Monitoring..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Build the service if it doesn't exist
echo "Building stock research service..."
if ! docker image inspect stock-research-service > /dev/null 2>&1; then
    docker build -t stock-research-service .
fi

# Create monitoring network if it doesn't exist
echo "Creating monitoring network..."
docker network create monitoring 2>/dev/null || true

# Start the monitoring stack
echo "Starting monitoring stack..."
cd monitoring
docker-compose up -d

# Wait for services to be ready
echo "Waiting for services to be ready..."
sleep 10

# Check service health
echo "Checking service health..."

# Check Prometheus
if curl -s http://localhost:9090/-/healthy > /dev/null; then
    echo "SUCCESS: Prometheus is running on http://localhost:9090"
else
    echo "ERROR: Prometheus health check failed"
fi

# Check Grafana
if curl -s http://localhost:4000/api/health > /dev/null; then
    echo "SUCCESS: Grafana is running on http://localhost:4000"
    echo "   Default credentials: admin/admin"
else
    echo "ERROR: Grafana health check failed"
fi

# Check Stock Research Service
if curl -s http://localhost:3000/health > /dev/null 2>&1 || curl -s http://localhost:3000/metrics > /dev/null; then
    echo "SUCCESS: Stock Research Service is running on http://localhost:3000"
else
    echo "ERROR: Stock Research Service health check failed"
fi

echo ""
echo "Monitoring Dashboard URLs:"
echo "   Prometheus: http://localhost:9090"
echo "   Grafana:    http://localhost:4000 (admin/admin)"
echo "   Service:    http://localhost:3000"
echo ""
echo "Key Metrics to Monitor:"
echo "   - Request Rate: rate(stock_research_requests_total[5m])"
echo "   - Latency: histogram_quantile(0.95, rate(stock_research_request_duration_seconds_bucket[5m]))"
echo "   - Error Rate: rate(stock_research_errors_total[5m])"
echo "   - Active Requests: stock_research_active_requests"
echo ""
echo "To stop monitoring: cd monitoring && docker-compose down"
echo "To view logs: cd monitoring && docker-compose logs -f" 