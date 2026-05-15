#!/bin/bash

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Job Scraper - Complete Sequential Deployment     ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"

# Phase 1: Cleanup
echo -e "\n${YELLOW}[Phase 1/7] Cleaning up existing resources...${NC}"
docker stop mongodb selenium job-api job-scraper 2>/dev/null || true
docker rm mongodb selenium job-api job-scraper 2>/dev/null || true
kubectl delete deployment --all 2>/dev/null || true
kubectl delete service --all 2>/dev/null || true
kubectl delete configmap --all 2>/dev/null || true
kubectl delete secret --all 2>/dev/null || true
kubectl delete hpa --all 2>/dev/null || true
echo -e "${GREEN}✓ Cleanup complete${NC}"

# Phase 2: Start Docker Services
echo -e "\n${YELLOW}[Phase 2/7] Starting Docker services...${NC}"
docker run -d --name mongodb -p 27017:27017 -e MONGO_INITDB_ROOT_USERNAME=admin -e MONGO_INITDB_ROOT_PASSWORD=changeme123 mongo:7.0
echo "Waiting for MongoDB..."
sleep 15

docker run -d --name selenium -p 4444:4444 -p 7900:7900 --shm-size=2gb seleniarm/standalone-chromium:latest
echo "Waiting for Selenium..."
sleep 15
echo -e "${GREEN}✓ Docker services running${NC}"

# Phase 3: Build Images
echo -e "\n${YELLOW}[Phase 3/7] Building Docker images...${NC}"
docker build -t job-api:latest ./api
docker build -t job-scraper:latest ./scraper
echo -e "${GREEN}✓ Docker images built${NC}"

# Phase 4: Deploy Kubernetes
echo -e "\n${YELLOW}[Phase 4/7] Deploying to Kubernetes...${NC}"
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/mongodb-deployment.yaml
kubectl apply -f k8s/service.yaml
echo "Waiting for MongoDB pod..."
sleep 20

kubectl apply -f k8s/selenium-deployment.yaml
echo "Waiting for Selenium pod..."
sleep 20

kubectl apply -f k8s/scraper-deployment.yaml
sleep 5

kubectl apply -f k8s/api-deployment.yaml
sleep 5

kubectl apply -f k8s/hpa.yaml
echo -e "${GREEN}✓ Kubernetes deployment complete${NC}"

# Phase 5: Verify
echo -e "\n${YELLOW}[Phase 5/7] Verifying deployment...${NC}"
echo -e "${BLUE}Running Pods:${NC}"
kubectl get pods

echo -e "\n${BLUE}Running Services:${NC}"
kubectl get svc

echo -e "\n${BLUE}HPA Status:${NC}"
kubectl get hpa
echo -e "${GREEN}✓ Deployment verified${NC}"

# Phase 6: Instructions
echo -e "\n${YELLOW}[Phase 6/7] Next steps...${NC}"
echo -e "${GREEN}✓ All services deployed!${NC}"
echo -e "\n${BLUE}In a new terminal, run:${NC}"
echo "  kubectl port-forward svc/api-service 8080:80"
echo -e "\n${BLUE}Then test API:${NC}"
echo "  curl http://localhost:8080/health"
echo "  curl http://localhost:8080/jobs"
echo -e "\n${BLUE}View logs:${NC}"
echo "  kubectl logs deployment/scraper-deployment -f"

# Phase 7: Display info
echo -e "\n${YELLOW}[Phase 7/7] Deployment information${NC}"
echo -e "${BLUE}API Documentation:${NC}"
echo "  http://localhost:8080/api/docs  (after port-forward)"
echo -e "\n${BLUE}Scale scraper:${NC}"
echo "  kubectl scale deployment scraper-deployment --replicas=10"
echo -e "\n${BLUE}Cleanup:${NC}"
echo "  kubectl delete all --all"
echo -e "\n${GREEN}✓ Deployment complete!${NC}\n"
