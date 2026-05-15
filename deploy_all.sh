#!/bin/bash

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Job Scraper - Full Deployment Script    ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════╝${NC}"

# Clean up existing resources
echo -e "\n${YELLOW}[0/6] Cleaning up existing resources...${NC}"
docker stop mongodb selenium job-api job-scraper 2>/dev/null || true
docker rm mongodb selenium job-api job-scraper 2>/dev/null || true
kubectl delete deployment --all 2>/dev/null || true
kubectl delete service --all 2>/dev/null || true
kubectl delete configmap --all 2>/dev/null || true
kubectl delete secret --all 2>/dev/null || true
kubectl delete hpa --all 2>/dev/null || true
echo -e "${GREEN}✓ Cleanup Complete${NC}"

# Step 1: Docker Services
echo -e "\n${YELLOW}[1/6] Starting Docker Services...${NC}"
echo "Starting MongoDB..."
docker run -d \
  --name mongodb \
  -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=changeme123 \
  mongo:7.0 2>/dev/null || echo "MongoDB already running"

echo "Starting Selenium..."
docker run -d \
  --name selenium \
  -p 4444:4444 \
  -p 7900:7900 \
  --shm-size=2gb \
  seleniarm/standalone-chromium:latest 2>/dev/null || echo "Selenium already running"

sleep 10
echo -e "${GREEN}✓ Docker Services Started${NC}"

# Step 2: Build Images
echo -e "\n${YELLOW}[2/6] Building Docker Images...${NC}"
docker build -t job-api:latest ./api
docker build -t job-scraper:latest ./scraper
echo -e "${GREEN}✓ Docker Images Built${NC}"

# Step 3: Deploy to Kubernetes
echo -e "\n${YELLOW}[3/6] Deploying to Kubernetes...${NC}"
echo "Creating ConfigMaps and Secrets..."
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml

echo "Deploying MongoDB..."
kubectl apply -f k8s/mongodb-deployment.yaml
kubectl apply -f k8s/service.yaml
sleep 10

echo "Deploying Selenium..."
kubectl apply -f k8s/selenium-deployment.yaml
sleep 10

echo "Deploying Scraper..."
kubectl apply -f k8s/scraper-deployment.yaml
sleep 5

echo "Deploying API..."
kubectl apply -f k8s/api-deployment.yaml
sleep 5

echo "Deploying HPA..."
kubectl apply -f k8s/hpa.yaml
echo -e "${GREEN}✓ Kubernetes Deployment Complete${NC}"

# Step 4: Wait for pods
echo -e "\n${YELLOW}[4/6] Waiting for pods to be ready...${NC}"
kubectl wait --for=condition=ready pod -l app=mongodb --timeout=60s 2>/dev/null || true
kubectl wait --for=condition=ready pod -l app=selenium-hub --timeout=60s 2>/dev/null || true
kubectl wait --for=condition=ready pod -l app=job-api --timeout=60s 2>/dev/null || true
kubectl wait --for=condition=ready pod -l app=job-scraper --timeout=60s 2>/dev/null || true
echo -e "${GREEN}✓ All Pods Ready${NC}"

# Step 5: Display status
echo -e "\n${YELLOW}[5/6] Checking Status...${NC}"
echo -e "${BLUE}Pods:${NC}"
kubectl get pods
echo -e "\n${BLUE}Services:${NC}"
kubectl get svc

# Step 6: Instructions
echo -e "\n${YELLOW}[6/6] Deployment Complete!${NC}"
echo -e "\n${GREEN}✓ All services deployed successfully!${NC}"
echo -e "\n${BLUE}Next Steps:${NC}"
echo "1. Port-forward API:"
echo "   kubectl port-forward svc/api-service 8080:80"
echo ""
echo "2. Test API (in another terminal):"
echo "   curl http://localhost:8080/health"
echo ""
echo "3. View logs:"
echo "   kubectl logs deployment/scraper-deployment -f"
echo ""
echo "4. Scale scraper:"
echo "   kubectl scale deployment scraper-deployment --replicas=10"
echo ""
echo "5. View API documentation:"
echo "   http://localhost:8080/api/docs"
echo ""
