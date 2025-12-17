# ECR Dev Container Implementation Plan - HTTP Agent
**Date:** December 15, 2025  
**Python Version:** 3.12  
**Package Manager:** uv  
**Framework:** Strands SDK  
**Deployment Target:** AWS Bedrock AgentCore Runtime  

## Container Structure

```
/workspace/
├── .env                          # Environment variables
├── strands.config.json           # Centralized configuration
├── agent.py                      # Main agent implementation
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Container definition
├── scripts/
│   ├── start.sh                 # Startup script
│   ├── deploy.sh                # Deploy to AgentCore
│   └── test.sh                  # Run tests
└── README.md                     # Documentation
```

## Dockerfile

```dockerfile
FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:${PATH}"

# Install AWS CLI
RUN curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip" && \
    unzip awscliv2.zip && \
    ./aws/install && \
    rm -rf aws awscliv2.zip

# Install bedrock-agentcore CLI
RUN uv pip install --system bedrock-agentcore-starter-toolkit

# Set working directory
WORKDIR /workspace

# Copy requirements and install dependencies
COPY requirements.txt .
RUN uv pip install --system -r requirements.txt

# Copy application files
COPY . .

# Mount points for local development
VOLUME ["/workspace", "/root/.aws"]

# Default command
CMD ["/workspace/scripts/start.sh"]
```

## Core Files

### `.env`
```bash
# Environment Configuration
ENVIRONMENT=local
AWS_REGION=us-west-1
BEDROCK_MODEL_ID=anthropic.claude-sonnet-4-20250514-v1:0
LOG_LEVEL=INFO
PORT=8000
```

### `strands.config.json`
```json
{
  "agent": {
    "name": "http-agent",
    "version": "1.0.0",
    "protocol": "HTTP"
  },
  "model": {
    "provider": "bedrock",
    "default_model_id": "anthropic.claude-sonnet-4-20250514-v1:0",
    "temperature": 0.7,
    "max_tokens": 4096
  },
  "deployment": {
    "runtime": "PYTHON_3_12",
    "type": "direct_code_deploy",
    "region": "us-west-2"
  },
  "local": {
    "port": 8000,
    "host": "0.0.0.0"
  }
}
```

### `requirements.txt`
```txt
bedrock-agentcore>=1.0.0
strands-agents>=0.5.0
strands-agents-tools>=0.1.0
boto3>=1.34.0
fastapi>=0.115.0
uvicorn>=0.32.0
pydantic>=2.0.0
python-dotenv>=1.0.0
```

### `agent.py`
```python
import os
import json
from pathlib import Path
from typing import Dict, Any

from dotenv import load_dotenv
from strands import Agent
from strands.models import BedrockModel
from strands_tools import calculator, current_time
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uvicorn

# Load environment and configuration
load_dotenv()
with open("strands.config.json") as f:
    config = json.load(f)

# Initialize model based on environment
model = BedrockModel(
    model_id=os.getenv("BEDROCK_MODEL_ID", config["model"]["default_model_id"]),
    temperature=config["model"]["temperature"],
    max_tokens=config["model"]["max_tokens"],
    region_name=os.getenv("AWS_REGION", config["deployment"]["region"])
)

# Initialize agent
agent = Agent(
    model=model,
    tools=[calculator, current_time],
    system_prompt="You are a helpful assistant."
)

# FastAPI app for HTTP mode
app = FastAPI(title=config["agent"]["name"])

class InvokeRequest(BaseModel):
    prompt: str
    session_id: str = "default"

@app.post("/invoke")
async def invoke(request: InvokeRequest):
    """Synchronous invocation"""
    result = agent(request.prompt)
    return {
        "result": result.message,
        "session_id": request.session_id
    }

@app.post("/invoke-stream")
async def invoke_stream(request: InvokeRequest):
    """Streaming invocation"""
    async def generate():
        for event in agent.stream(request.prompt):
            if event.type == "contentDeltaEvent":
                yield f"data: {json.dumps({'delta': event.delta})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")

# AgentCore Runtime integration
from bedrock_agentcore.runtime import BedrockAgentCoreApp
agentcore_app = BedrockAgentCoreApp()

@agentcore_app.entrypoint
def agentcore_handler(payload: Dict[str, Any], context: Dict[str, Any]):
    """AgentCore Runtime entrypoint"""
    prompt = payload.get("prompt", "Hello!")
    result = agent(prompt)
    return {"result": result.message}

if __name__ == "__main__":
    if os.getenv("ENVIRONMENT") == "local":
        # Local development with FastAPI
        uvicorn.run(
            app, 
            host=config["local"]["host"], 
            port=config["local"]["port"]
        )
    else:
        # AgentCore Runtime mode
        agentcore_app.run()
```

### `scripts/start.sh`
```bash
#!/bin/bash
set -e

# Load environment variables
source /workspace/.env

# Ensure AWS credentials are available
if [ ! -f ~/.aws/credentials ] && [ -z "$AWS_ACCESS_KEY_ID" ]; then
    echo "Warning: No AWS credentials found"
    echo "Mount ~/.aws or set AWS_ACCESS_KEY_ID"
fi

# Start the agent
python /workspace/agent.py
```

### `scripts/deploy.sh`
```bash
#!/bin/bash
set -e

# Load configuration
AGENT_NAME=$(cat strands.config.json | grep -o '"name":[^,]*' | cut -d'"' -f4)
RUNTIME=$(cat strands.config.json | grep -o '"runtime":[^,]*' | cut -d'"' -f4)

# Configure agent for AgentCore
agentcore configure \
    --entrypoint agent.py \
    --name $AGENT_NAME \
    --runtime $RUNTIME \
    --requirements-file requirements.txt \
    --deployment-type direct_code_deploy \
    --protocol HTTP \
    --non-interactive

# Deploy to AgentCore
agentcore launch --agent $AGENT_NAME --auto-update-on-conflict

# Show status
agentcore status --agent $AGENT_NAME
```

## Local Development Usage

### 1. Build Container
```bash
docker build -t my-company/http-agent:latest .
```

### 2. Push to ECR
```bash
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin $ECR_REGISTRY
docker tag my-company/http-agent:latest $ECR_REGISTRY/http-agent:latest
docker push $ECR_REGISTRY/http-agent:latest
```

### 3. Run Locally (with AWS SSO)
```bash
# SSO login first
aws sso login --profile my-company-dev

# Run container with credentials mounted
docker run -it \
  -p 8000:8000 \
  -v ~/.aws:/root/.aws:ro \
  -e ENVIRONMENT=local \
  $ECR_REGISTRY/http-agent:latest
```

### 4. Test Local Agent
```bash
curl -X POST http://localhost:8000/invoke \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is 2+2?"}'
```

### 5. Deploy to AgentCore
```bash
docker run -it \
  -v ~/.aws:/root/.aws:ro \
  $ECR_REGISTRY/http-agent:latest \
  /workspace/scripts/deploy.sh
```

## Docker Compose (Optional)
```yaml
version: '3.8'

services:
  http-agent:
    image: ${ECR_REGISTRY}/http-agent:latest
    ports:
      - "8000:8000"
    volumes:
      - ~/.aws:/root/.aws:ro
      - ./.env:/workspace/.env
    environment:
      - ENVIRONMENT=local
```

## Key Design Principles

1. **Single Container Template**: This is specifically for HTTP agents only
2. **Centralized Configuration**: All config in `strands.config.json` and `.env`
3. **AWS SSO Support**: Mount `~/.aws` directory for credential sharing
4. **Clean Separation**: Local dev (FastAPI) vs deployed (AgentCore) modes
5. **No Embedded Logic**: Model selection and auth handled via config files
6. **Simple Structure**: Minimal files, clear purpose for each

## Next Steps

1. Create separate container templates for:
   - A2A protocol agents (different structure)
   - MCP server agents (different structure)

2. Create a parent orchestrator that:
   - Manages multiple container types
   - Provides unified CLI for all agent types
   - Handles template selection

## Questions

1. **ECR Registry URL**: What is your ECR registry namespace?
2. **Default AWS Region**: Confirm us-west-2 as default?
3. **SSO Profile Name**: What AWS SSO profile name should we use as default?