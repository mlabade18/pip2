#!/bin/bash

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Job Scraper - Complete Reset & Deploy           ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"

# Phase 1: Verify Rancher Desktop
echo -e "\n${YELLOW}[1/6] Verifying Rancher Desktop...${NC}"
if ! docker ps > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker not running. Open Rancher Desktop app.${NC}"
    exit 1
fi
if ! kubectl cluster-info > /dev/null 2>&1; then
    echo -e "${RED}❌ Kubernetes not running. Check Rancher Desktop.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Rancher Desktop running${NC}"

# Phase 2: Clean everything
echo -e "\n${YELLOW}[2/6] Cleaning up all Kubernetes resources...${NC}"
kubectl delete all --all 2>/dev/null || true
kubectl delete configmap --all 2>/dev/null || true
kubectl delete secret --all 2>/dev/null || true
kubectl delete hpa --all 2>/dev/null || true
sleep 5
echo -e "${GREEN}✓ Cleanup complete${NC}"

# Phase 3: Build images
echo -e "\n${YELLOW}[3/6] Building Docker images...${NC}"
cd /Users/madhurilabade/PIP\ Project\ 2/pip2

echo "Building API image..."
docker build -t job-api:latest ./api --no-cache

echo "Building Scraper image..."
docker build -t job-scraper:latest ./scraper --no-cache

echo "Verifying images..."
docker images | grep job-
echo -e "${GREEN}✓ Docker images built${NC}"

# Phase 4: Deploy ConfigMap and Secrets
echo -e "\n${YELLOW}[4/6] Deploying ConfigMap and Secrets...${NC}"
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
sleep 3
echo -e "${GREEN}✓ ConfigMap and Secrets deployed${NC}"

# Phase 5: Deploy services in order
echo -e "\n${YELLOW}[5/6] Deploying services...${NC}"

echo "Deploying MongoDB..."
kubectl apply -f k8s/mongodb-deployment.yaml
kubectl apply -f k8s/service.yaml
echo "Waiting for MongoDB (30s)..."
sleep 30

echo "Deploying Selenium..."
kubectl apply -f k8s/selenium-deployment.yaml
echo "Waiting for Selenium (20s)..."
sleep 20

echo "Deploying API..."
kubectl apply -f k8s/api-deployment.yaml
echo "Waiting for API (15s)..."
sleep 15

echo "Deploying Scraper..."
kubectl apply -f k8s/scraper-deployment.yaml
echo "Waiting for Scraper (15s)..."
sleep 15

echo "Deploying HPA..."
kubectl apply -f k8s/hpa.yaml
echo -e "${GREEN}✓ All services deployed${NC}"

# Phase 6: Status report
echo -e "\n${YELLOW}[6/6] Final Status${NC}"
echo ""
echo -e "${BLUE}Pods:${NC}"
kubectl get pods
echo ""
echo -e "${BLUE}Services:${NC}"
kubectl get svc
echo ""
echo -e "${BLUE}HPA:${NC}"
kubectl get hpa
echo ""

# Check for pending pods
PENDING=$(kubectl get pods | grep -c Pending || true)
if [ "$PENDING" -gt 0 ]; then
    echo -e "${YELLOW}⚠️  Warning: $PENDING pods still pending${NC}"
    echo "Troubleshooting:"
    echo "  kubectl describe pod POD_NAME"
    echo "  kubectl logs deployment/DEPLOYMENT_NAME"
else
    echo -e "${GREEN}✓ All pods deployed!${NC}"
fi

echo ""
echo -e "${BLUE}Next steps:${NC}"
echo "1. kubectl port-forward svc/api-service 8080:80"
echo "2. curl http://localhost:8080/health"
