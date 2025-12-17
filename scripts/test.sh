#!/bin/bash
set -e

echo "Testing HTTP Agent..."

# Determine if we're testing local or deployed
if [ "${1}" == "deployed" ]; then
    AGENT_NAME=$(python -c "import json; print(json.load(open('strands.config.json'))['agent']['name'])")
    
    echo "Testing deployed agent: ${AGENT_NAME}"
    
    # Test basic invocation
    echo "Test 1: Basic invocation"
    agentcore invoke '{"prompt": "What is the current date?"}' --agent "${AGENT_NAME}"
    
    # Test with session ID
    echo "Test 2: With session ID"
    agentcore invoke '{"prompt": "What is the weather in Seattle?", "session_id": "test-session"}' --agent "${AGENT_NAME}"
    
else
    # Local testing
    PORT=${PORT:-8000}
    BASE_URL="http://localhost:${PORT}"
    
    echo "Testing local agent at ${BASE_URL}"
    
    # Wait for service to be ready
    echo "Waiting for service to be ready..."
    for i in {1..30}; do
        if curl -s "${BASE_URL}/health" > /dev/null; then
            echo "Service is ready!"
            break
        fi
        sleep 1
    done
    
    # Health check
    echo "Test 1: Health check"
    curl -s "${BASE_URL}/health" | python -m json.tool
    
    # Basic invocation
    echo -e "\nTest 2: Basic invocation"
    curl -s -X POST "${BASE_URL}/invoke" \
        -H "Content-Type: application/json" \
        -d '{"prompt": "What is the current date?"}' | python -m json.tool
    
    # Weather tool
    echo -e "\nTest 3: Weather tool"
    curl -s -X POST "${BASE_URL}/invoke" \
        -H "Content-Type: application/json" \
        -d '{"prompt": "What is the weather in Seattle?"}' | python -m json.tool
    
    # Calculate tool
    echo -e "\nTest 4: Calculate tool"
    curl -s -X POST "${BASE_URL}/invoke" \
        -H "Content-Type: application/json" \
        -d '{"prompt": "What is the sum of 15, 27, and 38?"}' | python -m json.tool
    
    # Streaming test
    echo -e "\nTest 5: Streaming (first 5 events)"
    curl -s -X POST "${BASE_URL}/invoke-stream" \
        -H "Content-Type: application/json" \
        -d '{"prompt": "Tell me a short fact about AWS"}' | head -5
fi

echo -e "\nAll tests completed!"