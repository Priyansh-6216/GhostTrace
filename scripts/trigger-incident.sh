#!/bin/bash

# Fake Incident Generator for GhostTrace Demo
# This script simulates production incidents for testing GhostTrace

set -e

echo "🚀 Starting GhostTrace Demo Incident Simulation"
echo "=============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to make HTTP requests
make_request() {
    local url=$1
    local method=${2:-GET}
    local data=$3

    if [ "$method" = "POST" ] && [ -n "$data" ]; then
        curl -s -X POST -H "Content-Type: application/json" -d "$data" "$url"
    else
        curl -s -X "$method" "$url"
    fi
}

# Function to wait with countdown
wait_with_countdown() {
    local seconds=$1
    local message=$2

    echo -e "${BLUE}$message${NC}"
    for ((i=seconds; i>0; i--)); do
        echo -n "$i..."
        sleep 1
    done
    echo ""
}

# Check if services are running
echo -e "${YELLOW}Checking if demo services are running...${NC}"

if ! curl -s http://localhost:8001/health > /dev/null; then
    echo -e "${RED}❌ Checkout service not running on port 8001${NC}"
    echo "Please start the services with: docker-compose up"
    exit 1
fi

if ! curl -s http://localhost:8002/health > /dev/null; then
    echo -e "${RED}❌ Payment service not running on port 8002${NC}"
    echo "Please start the services with: docker-compose up"
    exit 1
fi

if ! curl -s http://localhost:8003/health > /dev/null; then
    echo -e "${RED}❌ Inventory service not running on port 8003${NC}"
    echo "Please start the services with: docker-compose up"
    exit 1
fi

echo -e "${GREEN}✅ All demo services are running${NC}"

# Phase 1: Normal operation
echo ""
echo -e "${GREEN}📊 Phase 1: Normal Operation${NC}"
echo "Testing normal checkout flow..."

# Test successful checkout
checkout_data='{
  "user_id": "user_123",
  "items": [
    {"id": "item_1", "price": 29.99, "quantity": 2},
    {"id": "item_2", "price": 15.50, "quantity": 1}
  ],
  "payment_method": "credit_card"
}'

response=$(make_request "http://localhost:8001/checkout" "POST" "$checkout_data")
if echo "$response" | grep -q "completed"; then
    echo -e "${GREEN}✅ Normal checkout successful${NC}"
else
    echo -e "${RED}❌ Normal checkout failed${NC}"
    echo "Response: $response"
fi

wait_with_countdown 3 "Waiting before triggering failures..."

# Phase 2: Trigger payment service timeout
echo ""
echo -e "${RED}💥 Phase 2: Payment Service Timeout${NC}"
echo "Enabling payment timeout failure mode..."

make_request "http://localhost:8002/simulate/failure/timeout" "POST"

echo "Testing checkout with payment timeout..."
response=$(make_request "http://localhost:8001/checkout" "POST" "$checkout_data")
if echo "$response" | grep -q "Payment failed\|timeout"; then
    echo -e "${GREEN}✅ Payment timeout triggered as expected${NC}"
else
    echo -e "${YELLOW}⚠️  Payment timeout may not have triggered${NC}"
    echo "Response: $response"
fi

wait_with_countdown 5 "Payment service timing out..."

# Phase 3: Trigger checkout service retries and high latency
echo ""
echo -e "${RED}🔄 Phase 3: Checkout Service Retries${NC}"
echo "Enabling high latency mode in checkout service..."

make_request "http://localhost:8001/simulate/failure/high_latency" "POST"

echo "Testing checkout with retries and latency..."
start_time=$(date +%s)
response=$(timeout 30 make_request "http://localhost:8001/checkout" "POST" "$checkout_data" || echo "timeout")
end_time=$(date +%s)
duration=$((end_time - start_time))

if [ "$response" = "timeout" ] || echo "$response" | grep -q "timeout\|failed"; then
    echo -e "${GREEN}✅ High latency and retries triggered (took ${duration}s)${NC}"
else
    echo -e "${YELLOW}⚠️  High latency may not have triggered properly${NC}"
fi

wait_with_countdown 3 "Services experiencing high latency..."

# Phase 4: Trigger payment throttling (DynamoDB simulation)
echo ""
echo -e "${RED}🚫 Phase 4: Payment Throttling${NC}"
echo "Enabling DynamoDB throttling simulation..."

make_request "http://localhost:8002/simulate/failure/throttling" "POST"

echo "Testing checkout with throttling..."
for i in {1..3}; do
    echo "Attempt $i:"
    response=$(make_request "http://localhost:8001/checkout" "POST" "$checkout_data")
    if echo "$response" | grep -q "throttling\|429"; then
        echo -e "${GREEN}  ✅ Throttling triggered on attempt $i${NC}"
        break
    else
        echo -e "${YELLOW}  ⚠️  Attempt $i did not trigger throttling${NC}"
    fi
    sleep 2
done

wait_with_countdown 5 "DynamoDB throttling occurring..."

# Phase 5: Recovery
echo ""
echo -e "${GREEN}🔧 Phase 5: Recovery${NC}"
echo "Disabling all failure modes..."

make_request "http://localhost:8001/simulate/recovery" "POST"
make_request "http://localhost:8002/simulate/recovery" "POST"
make_request "http://localhost:8003/simulate/recovery" "POST"

echo "Testing recovery - normal checkout should work again..."
response=$(make_request "http://localhost:8001/checkout" "POST" "$checkout_data")
if echo "$response" | grep -q "completed"; then
    echo -e "${GREEN}✅ Services recovered successfully${NC}"
else
    echo -e "${RED}❌ Recovery failed${NC}"
    echo "Response: $response"
fi

# Phase 6: Generate incident report
echo ""
echo -e "${BLUE}📋 Phase 6: Incident Summary${NC}"
echo "Demo incident simulation completed!"
echo ""
echo "📊 Incident Timeline:"
echo "  1. Normal operation - checkouts working"
echo "  2. Payment service timeout introduced"
echo "  3. Checkout service retries with high latency"
echo "  4. DynamoDB throttling simulation"
echo "  5. Services recovered"
echo ""
echo "🎯 Expected GhostTrace Analysis:"
echo "  • Root cause: Payment service timeout leading to retry storm"
echo "  • Affected services: checkout-service, payment-service"
echo "  • Impact: Increased latency, failed payments, potential revenue loss"
echo "  • Recommendation: Rollback payment service, add circuit breaker"
echo ""
echo "📝 To trigger real GhostTrace analysis:"
echo "  POST http://localhost:8080/api/incidents/trigger"
echo "  Then: GET http://localhost:8081/api/collector/collect/{incident-id}"

echo ""
echo -e "${GREEN}🎉 Demo simulation completed successfully!${NC}"