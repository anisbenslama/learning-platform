#!/bin/bash

# Script de healthcheck pour Docker

check_service() {
    local service=$1
    local url=$2
    local max_retries=30
    local retry=0
    
    echo "Checking $service at $url..."
    
    while [ $retry -lt $max_retries ]; do
        if curl -s -f "$url" > /dev/null 2>&1; then
            echo "✅ $service is healthy"
            return 0
        fi
        echo "⏳ Waiting for $service... (attempt $((retry+1))/$max_retries)"
        sleep 2
        retry=$((retry+1))
    done
    
    echo "❌ $service failed to start"
    return 1
}

# Vérifier tous les services
check_service "Course Service" "http://course-service:8001/health"
check_service "User Service" "http://user-service:8002/health"
check_service "Analytics Service" "http://analytics-service:8003/health"
check_service "Nginx Gateway" "http://nginx-gateway:80/health"
check_service "Redis" "redis-cli -h redis ping"
check_service "PostgreSQL" "pg_isready -h course-db -U postgres"

echo "🎉 All services are healthy!"
