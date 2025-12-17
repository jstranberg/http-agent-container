#!/bin/bash
set -e

echo "Starting HTTP Agent Container..."

# Load environment variables if .env exists
if [ -f /workspace/.env ]; then
    export $(cat /workspace/.env | grep -v '^#' | xargs)
fi

# Check for AWS credentials
if [ ! -f ~/.aws/credentials ] && [ -z "$AWS_ACCESS_KEY_ID" ]; then
    echo "⚠️  Warning: No AWS credentials found"
    echo "   Mount ~/.aws directory or set AWS_ACCESS_KEY_ID"
    echo "   Continuing with instance profile/role credentials if available..."
fi

# Log configuration
echo "Configuration:"
echo "  Environment: ${ENVIRONMENT}"
echo "  AWS Region: ${AWS_REGION}"
echo "  Model: ${BEDROCK_MODEL_ID}"
echo "  Port: ${PORT}"

# Start the agent
cd /workspace
python agent/agent.py