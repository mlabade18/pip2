#!/bin/bash

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}Cleaning up Docker and Kubernetes...${NC}"

# Stop and remove Docker containers
echo -e "${BLUE}Stopping Docker containers...${NC}"
docker stop mongodb selenium job-api job-scraper 2>/dev/null
docker rm mongodb selenium job-api job-scraper 2>/dev/null
echo -e "${GREEN}✓ Docker containers cleaned${NC}"

# Delete Kubernetes resources
echo -e "${BLUE}Deleting Kubernetes resources...${NC}"
kubectl delete deployment --all 2>/dev/null
kubectl delete service --all 2>/dev/null
kubectl delete configmap --all 2>/dev/null
kubectl delete secret --all 2>/dev/null
kubectl delete hpa --all 2>/dev/null
echo -e "${GREEN}✓ Kubernetes resources cleaned${NC}"

# Remove Docker images (optional)
read -p "Remove Docker images? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    docker rmi job-api:latest job-scraper:latest 2>/dev/null
    echo -e "${GREEN}✓ Docker images removed${NC}"
fi

echo -e "${GREEN}✓ Cleanup complete!${NC}"
