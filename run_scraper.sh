#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Job Scraper Setup${NC}"
echo "================================"

# Check if Docker containers are running
echo -e "${BLUE}Checking services...${NC}"

# Check MongoDB
if ! docker ps | grep -q mongodb; then
    echo "Starting MongoDB..."
    docker run -d \
      --name mongodb \
      -p 27017:27017 \
      -e MONGO_INITDB_ROOT_USERNAME=admin \
      -e MONGO_INITDB_ROOT_PASSWORD=changeme123 \
      mongo:7.0
    sleep 3
fi

# Check Selenium
if ! docker ps | grep -q selenium; then
    echo "Starting Selenium..."
    docker run -d \
      --name selenium \
      -p 4444:4444 \
      selenium/standalone-chrome:latest
    sleep 5
fi

echo -e "${GREEN}✓ Services ready${NC}"

# Set environment
export MONGO_URL=mongodb://admin:changeme123@localhost:27017
export SELENIUM_URL=http://localhost:4444
export RUN_MODE=${1:-once}
export SCRAPE_INTERVAL=${2:-3600}

cd /Users/madhurilabade/PIP\ Project\ 2/pip2/scraper

echo -e "${BLUE}Running scraper in $RUN_MODE mode${NC}"
python main.py
