#!/bin/bash

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Job Scraper Services Setup${NC}"
echo -e "${BLUE}================================${NC}"

# Function to check if container is running
is_container_running() {
    docker ps | grep -q "$1"
    return $?
}

# Function to check if image exists
image_exists() {
    docker images | grep -q "$1"
    return $?
}

# Remove old containers if they exist
cleanup_containers() {
    for container in mongodb selenium; do
        if docker ps -a | grep -q "$container"; then
            echo -e "${YELLOW}Removing old $container container...${NC}"
            docker stop "$container" 2>/dev/null
            docker rm "$container" 2>/dev/null
        fi
    done
}

# Start MongoDB
start_mongodb() {
    echo -e "${BLUE}Starting MongoDB...${NC}"
    docker run -d \
      --name mongodb \
      -p 27017:27017 \
      -e MONGO_INITDB_ROOT_USERNAME=admin \
      -e MONGO_INITDB_ROOT_PASSWORD=changeme123 \
      --health-cmd='mongosh --eval "db.adminCommand(\"ping\")"' \
      --health-interval=10s \
      --health-timeout=5s \
      --health-retries=3 \
      mongo:7.0
    
    sleep 3
    if is_container_running mongodb; then
        echo -e "${GREEN}✓ MongoDB started${NC}"
        echo -e "${BLUE}  Connection: mongodb://admin:changeme123@localhost:27017${NC}"
    else
        echo -e "${RED}✗ MongoDB failed to start${NC}"
        return 1
    fi
}

# Start Selenium (ARM64 compatible version)
start_selenium() {
    echo -e "${BLUE}Starting Selenium Hub (ARM64-compatible)...${NC}"
    docker run -d \
      --name selenium \
      -p 4444:4444 \
      -p 7900:7900 \
      --shm-size=2gb \
      seleniarm/standalone-chromium:latest
    
    sleep 5
    if is_container_running selenium; then
        echo -e "${GREEN}✓ Selenium started${NC}"
        echo -e "${BLUE}  Connection: http://localhost:4444${NC}"
        echo -e "${BLUE}  VNC (optional): localhost:7900${NC}"
    else
        echo -e "${RED}✗ Selenium failed to start${NC}"
        return 1
    fi
}

# Main execution
cleanup_containers
start_mongodb
start_selenium

echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}✓ All services started!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo -e "${BLUE}Environment Variables:${NC}"
echo "export MONGO_URL=mongodb://admin:changeme123@localhost:27017"
echo "export SELENIUM_URL=http://localhost:4444"
echo ""
echo -e "${BLUE}Next Steps:${NC}"
echo "1. cd /Users/madhurilabade/PIP\ Project\ 2/pip2/scraper"
echo "2. export RUN_MODE=once"
echo "3. python main.py"
echo ""
