#!/bin/bash

echo "========================================================"
echo "Starting SRJ Project (Backend, Frontend, AI, DB, MinIO)"
echo "========================================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
  echo "Error: Docker is not running or not installed."
  echo "Please start Docker and try again."
  exit 1
fi

echo "Docker is running. Building and starting containers..."
docker-compose down
docker-compose up -d --build

echo ""
echo "========================================================"
echo "System is starting up..."
echo "Please allow a few minutes for the AI models and DB to initialize."
echo ""
echo "Access the Application:"
echo "  - Frontend Web App: http://localhost"
echo "  - Backend API Docs: http://localhost:18000/docs"
echo "  - MinIO Console:    http://localhost:9001"
echo "  - Adminer (DB GUI): http://localhost:18080"
echo "========================================================"

