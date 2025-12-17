"""
Model factory for creating different model providers according to Strands SDK documentation.
https://strandsagents.com/latest/documentation/docs/user-guide/concepts/model-providers/
"""

import os
from typing import Any, Dict, Optional
from strands.models import (
    BedrockModel,
    OpenAIModel,
    AnthropicModel,
    OllamaModel,
    CohereModel,
    MistralAIModel,
)


class ModelFactory:
    """Factory for creating model instances based on provider configuration."""
    
    @staticmethod
    def create_model(
        provider: str,
        model_config: Dict[str, Any],
        credentials: Dict[str, Any]
    ) -> Any:
        """
        Create a model instance based on provider type.
        
        Args:
            provider: Model provider name (bedrock, openai, anthropic, ollama, etc.)
            model_config: Model configuration from config file
            credentials: Provider credentials from environment
        
        Returns:
            Model instance for the specified provider
        """
        provider = provider.lower()
        
        if provider == "bedrock":
            return ModelFactory._create_bedrock_model(model_config)
        
        elif provider == "openai":
            return ModelFactory._create_openai_model(model_config, credentials)
        
        elif provider == "anthropic":
            return ModelFactory._create_anthropic_model(model_config, credentials)
        
        elif provider == "ollama":
            return ModelFactory._create_ollama_model(model_config, credentials)
        
        elif provider == "cohere":
            return ModelFactory._create_cohere_model(model_config, credentials)
        
        elif provider == "mistral":
            return ModelFactory._create_mistral_model(model_config, credentials)
        
        else:
            raise ValueError(f"Unsupported model provider: {provider}")
    
    @staticmethod
    def _create_bedrock_model(config: Dict[str, Any]) -> BedrockModel:
        """Create Bedrock model instance."""
        return BedrockModel(
            model_id=os.getenv("BEDROCK_MODEL_ID", config.get("default_model_id")),
            temperature=config.get("temperature", 0.7),
            max_tokens=config.get("max_tokens", 4096),
            region_name=os.getenv("AWS_REGION", "us-east-1")
        )
    
    @staticmethod
    def _create_openai_model(
        config: Dict[str, Any],
        credentials: Dict[str, Any]
    ) -> OpenAIModel:
        """Create OpenAI model instance."""
        openai_creds = credentials.get("openai", {})
        
        if not openai_creds.get("api_key"):
            raise ValueError("OPENAI_API_KEY environment variable is required for OpenAI provider")
        
        return OpenAIModel(
            model_id=config.get("default_model_id", "gpt-4"),
            api_key=openai_creds["api_key"],
            organization=openai_creds.get("org_id"),
            temperature=config.get("temperature", 0.7),
            max_tokens=config.get("max_tokens", 4096)
        )
    
    @staticmethod
    def _create_anthropic_model(
        config: Dict[str, Any],
        credentials: Dict[str, Any]
    ) -> AnthropicModel:
        """Create Anthropic model instance."""
        anthropic_creds = credentials.get("anthropic", {})
        
        if not anthropic_creds.get("api_key"):
            raise ValueError("ANTHROPIC_API_KEY environment variable is required for Anthropic provider")
        
        return AnthropicModel(
            model_id=config.get("default_model_id", "claude-3-opus-20240229"),
            api_key=anthropic_creds["api_key"],
            temperature=config.get("temperature", 0.7),
            max_tokens=config.get("max_tokens", 4096)
        )
    
    @staticmethod
    def _create_ollama_model(
        config: Dict[str, Any],
        credentials: Dict[str, Any]
    ) -> OllamaModel:
        """Create Ollama model instance."""
        ollama_creds = credentials.get("ollama", {})
        
        host = ollama_creds.get("host", "http://localhost")
        port = ollama_creds.get("port", "11434")
        base_url = f"{host}:{port}"
        
        return OllamaModel(
            model_id=config.get("default_model_id", "llama2"),
            base_url=base_url,
            temperature=config.get("temperature", 0.7),
            max_tokens=config.get("max_tokens", 4096)
        )
    
    @staticmethod
    def _create_cohere_model(
        config: Dict[str, Any],
        credentials: Dict[str, Any]
    ) -> CohereModel:
        """Create Cohere model instance."""
        cohere_creds = credentials.get("cohere", {})
        
        if not cohere_creds.get("api_key"):
            raise ValueError("COHERE_API_KEY environment variable is required for Cohere provider")
        
        return CohereModel(
            model_id=config.get("default_model_id", "command"),
            api_key=cohere_creds["api_key"],
            temperature=config.get("temperature", 0.7),
            max_tokens=config.get("max_tokens", 4096)
        )
    
    @staticmethod
    def _create_mistral_model(
        config: Dict[str, Any],
        credentials: Dict[str, Any]
    ) -> MistralAIModel:
        """Create Mistral model instance."""
        mistral_creds = credentials.get("mistral", {})
        
        if not mistral_creds.get("api_key"):
            raise ValueError("MISTRAL_API_KEY environment variable is required for Mistral provider")
        
        return MistralAIModel(
            model_id=config.get("default_model_id", "mistral-medium"),
            api_key=mistral_creds["api_key"],
            temperature=config.get("temperature", 0.7),
            max_tokens=config.get("max_tokens", 4096)
        )