#!/bin/bash
set -e

echo "Deploying to AWS Bedrock AgentCore Runtime..."

# Load configuration
AGENT_NAME=$(python -c "import json; print(json.load(open('strands.config.json'))['agent']['name'])")
RUNTIME=$(python -c "import json; print(json.load(open('strands.config.json'))['deployment']['runtime'])")
REGION=$(python -c "import json; print(json.load(open('strands.config.json'))['deployment']['region'])")

echo "Agent: ${AGENT_NAME}"
echo "Runtime: ${RUNTIME}"
echo "Region: ${REGION}"

# Configure agent for AgentCore if not already configured
if [ ! -f .bedrock_agentcore.yaml ]; then
    echo "Configuring agent for AgentCore Runtime..."
    agentcore configure \
        --entrypoint agent/agent.py \
        --name "${AGENT_NAME}" \
        --runtime "${RUNTIME}" \
        --requirements-file requirements.txt \
        --deployment-type direct_code_deploy \
        --protocol HTTP \
        --region "${REGION}" \
        --non-interactive
else
    echo "Using existing AgentCore configuration"
fi

# Deploy to AgentCore
echo "Launching agent to AgentCore Runtime..."
agentcore launch --agent "${AGENT_NAME}" --auto-update-on-conflict

# Show status
echo "Getting deployment status..."
agentcore status --agent "${AGENT_NAME}" --verbose

echo "Deployment complete!"
echo ""
echo "Test with:"
echo "  agentcore invoke '{\"prompt\": \"What is the weather in Seattle?\"}' --agent ${AGENT_NAME}"