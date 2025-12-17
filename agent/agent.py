"""
Slim HTTP agent implementation focused on core agent logic.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from strands import Agent
from bedrock_agentcore.runtime import BedrockAgentCoreApp
import uvicorn

# Import utilities
from utils import Config, ModelFactory, create_app
from tools.custom_tools import get_current_date, get_weather

# Initialize configuration
config = Config()

# Create model using factory based on provider
model_config = config.get_model_config()
provider = model_config.get("provider", "bedrock")
credentials = config.get_provider_credentials()

model = ModelFactory.create_model(provider, model_config, credentials)

# Initialize agent
agent = Agent(
    model=model,
    tools=[get_current_date, get_weather],
    system_prompt=config.system_prompt
)

# Create FastAPI app for local development
app = create_app(agent, config.get_agent_config())

# AgentCore Runtime integration
agentcore_app = BedrockAgentCoreApp()

@agentcore_app.entrypoint
def handler(payload: Dict[str, Any], context: Dict[str, Any]):
    """AgentCore Runtime entrypoint."""
    prompt = payload.get("prompt", "Hello!")
    result = agent(prompt)
    
    return {
        "result": result.message,
        "session_id": payload.get("session_id", "default"),
        "metadata": {
            "agent": config.agent_name,
            "provider": provider,
            "usage": result.metrics.accumulated_usage if result.metrics else None
        }
    }

if __name__ == "__main__":
    if config.is_local:
        # Local development mode
        print(f"Starting {config.agent_name} in local mode...")
        print(f"Model Provider: {provider}")
        uvicorn.run(app, host=config.host, port=config.port)
    else:
        # AgentCore Runtime mode
        print(f"Starting {config.agent_name} in AgentCore mode...")
        agentcore_app.run()