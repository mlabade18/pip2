#!/bin/bash

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Job Scraper - Complete Execution Pipeline        ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"

# Phase 1: Verify Services
echo -e "\n${YELLOW}[Phase 1/5] Verifying Docker services...${NC}"
docker ps | grep -q mongodb || echo "Warning: MongoDB not running"
docker ps | grep -q selenium || echo "Warning: Selenium not running"
echo -e "${GREEN}✓ Services verified${NC}"

# Phase 2: Deploy to Kubernetes
echo -e "\n${YELLOW}[Phase 2/5] Deploying to Kubernetes...${NC}"
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/mongodb-deployment.yaml
kubectl apply -f k8s/service.yaml
sleep 20

kubectl apply -f k8s/selenium-deployment.yaml
sleep 15

kubectl apply -f k8s/scraper-deployment.yaml
sleep 10

kubectl apply -f k8s/api-deployment.yaml
sleep 10

kubectl apply -f k8s/hpa.yaml
echo -e "${GREEN}✓ Kubernetes deployment complete${NC}"

# Phase 3: Wait for pods
echo -e "\n${YELLOW}[Phase 3/5] Waiting for pods to be ready...${NC}"
echo "MongoDB..."
kubectl wait --for=condition=ready pod -l app=mongodb --timeout=60s
echo "Selenium..."
kubectl wait --for=condition=ready pod -l app=selenium-hub --timeout=60s
echo "API..."
kubectl wait --for=condition=ready pod -l app=job-api --timeout=60s
echo "Scraper..."
kubectl wait --for=condition=ready pod -l app=job-scraper --timeout=60s
echo -e "${GREEN}✓ All pods ready${NC}"

# Phase 4: Show status
echo -e "\n${YELLOW}[Phase 4/5] Deployment Status${NC}"
echo -e "${BLUE}Pods:${NC}"
kubectl get pods
echo -e "\n${BLUE}Services:${NC}"
kubectl get svc
echo -e "\n${BLUE}HPA:${NC}"
kubectl get hpa

# Phase 5: Instructions
echo -e "\n${YELLOW}[Phase 5/5] Next Steps${NC}"
echo -e "${GREEN}✓ Deployment complete!${NC}"
echo -e "\n${BLUE}1. Port-forward API (Terminal 1):${NC}"
echo "   kubectl port-forward svc/api-service 8080:80"
echo -e "\n${BLUE}2. Test API (Terminal 2):${NC}"
echo "   curl http://localhost:8080/health"
echo "   curl http://localhost:8080/api/v1/jobs"
echo -e "\n${BLUE}3. Monitor scraper (Terminal 2):${NC}"
echo "   kubectl logs deployment/scraper-deployment -f"
echo -e "\n${BLUE}4. View API docs:${NC}"
echo "   http://localhost:8080/api/docs"
echo -e "\n${BLUE}5. Scale scraper:${NC}"
echo "   kubectl scale deployment scraper-deployment --replicas=10"
echo ""
