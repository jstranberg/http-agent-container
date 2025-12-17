"""
FastAPI application and endpoints for local development.
"""

import json
from typing import Any, Dict
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from strands import Agent


class InvokeRequest(BaseModel):
    """Request model for agent invocation."""
    prompt: str
    session_id: str = "default"


def create_app(agent: Agent, config: Dict[str, Any]) -> FastAPI:
    """
    Create FastAPI application with configured endpoints.
    
    Args:
        agent: Strands agent instance
        config: Application configuration
    
    Returns:
        Configured FastAPI application
    """
    app = FastAPI(
        title=config.get("name", "HTTP Agent"),
        version=config.get("version", "1.0.0"),
        description="HTTP Agent powered by Strands SDK"
    )
    
    @app.post("/invoke")
    async def invoke(request: InvokeRequest):
        """Synchronous invocation endpoint."""
        try:
            result = agent(request.prompt)
            return {
                "result": result.message,
                "session_id": request.session_id,
                "usage": result.metrics.accumulated_usage if result.metrics else None
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/invoke-stream")
    async def invoke_stream(request: InvokeRequest):
        """Streaming invocation endpoint."""
        async def generate():
            try:
                for event in agent.stream(request.prompt):
                    if event.type == "contentDeltaEvent":
                        yield f"data: {json.dumps({'delta': event.delta})}\n\n"
                    elif event.type == "contentCompleteEvent":
                        yield f"data: {json.dumps({'complete': True})}\n\n"
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
        
        return StreamingResponse(generate(), media_type="text/event-stream")
    
    @app.get("/health")
    async def health():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "agent": config.get("name", "http-agent"),
            "version": config.get("version", "1.0.0")
        }
    
    @app.get("/info")
    async def info():
        """Agent information endpoint."""
        return {
            "agent": config.get("name", "http-agent"),
            "version": config.get("version", "1.0.0"),
            "protocol": config.get("protocol", "HTTP"),
            "model_provider": agent.model.__class__.__name__
        }
    
    return app