"""
Configuration management utilities.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv


class Config:
    """Centralized configuration management."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration from environment and config file."""
        # Load environment variables
        load_dotenv()
        
        # Load config file
        if config_path is None:
            config_path = Path(__file__).parent.parent / "strands.config.json"
        
        with open(config_path) as f:
            self._config = json.load(f)
        
        # Store environment
        self.environment = os.getenv("ENVIRONMENT", "local")
        self.is_local = self.environment == "local"
    
    def get_agent_config(self) -> Dict[str, Any]:
        """Get agent configuration."""
        return self._config.get("agent", {})
    
    def get_model_config(self) -> Dict[str, Any]:
        """Get model configuration with environment overrides."""
        model_config = self._config.get("model", {}).copy()
        
        # Override with environment variables if present
        if os.getenv("MODEL_PROVIDER"):
            model_config["provider"] = os.getenv("MODEL_PROVIDER")
        
        if os.getenv("MODEL_ID"):
            model_config["default_model_id"] = os.getenv("MODEL_ID")
        
        if os.getenv("MODEL_TEMPERATURE"):
            model_config["temperature"] = float(os.getenv("MODEL_TEMPERATURE"))
        
        if os.getenv("MAX_TOKENS"):
            model_config["max_tokens"] = int(os.getenv("MAX_TOKENS"))
        
        return model_config
    
    def get_deployment_config(self) -> Dict[str, Any]:
        """Get deployment configuration."""
        deployment = self._config.get("deployment", {}).copy()
        
        # Override region if set in environment
        if os.getenv("AWS_REGION"):
            deployment["region"] = os.getenv("AWS_REGION")
        
        return deployment
    
    def get_local_config(self) -> Dict[str, Any]:
        """Get local development configuration."""
        local = self._config.get("local", {}).copy()
        
        # Override port if set in environment
        if os.getenv("PORT"):
            local["port"] = int(os.getenv("PORT"))
        
        return local
    
    def get_provider_credentials(self) -> Dict[str, Any]:
        """Get model provider credentials from environment."""
        credentials = {}
        
        # OpenAI
        if os.getenv("OPENAI_API_KEY"):
            credentials["openai"] = {
                "api_key": os.getenv("OPENAI_API_KEY"),
                "org_id": os.getenv("OPENAI_ORG_ID")
            }
        
        # Anthropic
        if os.getenv("ANTHROPIC_API_KEY"):
            credentials["anthropic"] = {
                "api_key": os.getenv("ANTHROPIC_API_KEY")
            }
        
        # Ollama
        if os.getenv("OLLAMA_HOST"):
            credentials["ollama"] = {
                "host": os.getenv("OLLAMA_HOST"),
                "port": os.getenv("OLLAMA_PORT", "11434")
            }
        
        # Cohere
        if os.getenv("COHERE_API_KEY"):
            credentials["cohere"] = {
                "api_key": os.getenv("COHERE_API_KEY")
            }
        
        # Mistral
        if os.getenv("MISTRAL_API_KEY"):
            credentials["mistral"] = {
                "api_key": os.getenv("MISTRAL_API_KEY")
            }
        
        return credentials
    
    @property
    def agent_name(self) -> str:
        """Get agent name."""
        return self.get_agent_config().get("name", "http-agent")
    
    @property
    def agent_version(self) -> str:
        """Get agent version."""
        return self.get_agent_config().get("version", "1.0.0")
    
    @property
    def system_prompt(self) -> str:
        """Get system prompt."""
        return self.get_agent_config().get(
            "system_prompt",
            "You are a helpful AI assistant."
        )
    
    @property
    def port(self) -> int:
        """Get local server port."""
        return self.get_local_config().get("port", 8000)
    
    @property
    def host(self) -> str:
        """Get local server host."""
        return self.get_local_config().get("host", "0.0.0.0")