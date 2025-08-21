"""
API Routes for AurielAI Gateway

Defines all API routes and handles request routing to appropriate AI services.
Provides unified interface for accessing 50+ AI services with intelligent routing,
request transformation, and response aggregation.
"""

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import httpx
import asyncio
from service_registry import ServiceRegistry
from load_balancing.round_robin import RoundRobinBalancer
from circuit_breakers.breaker_config import CircuitBreaker


class VideoProcessingRequest(BaseModel):
    """Unified request model for video processing"""
    video_path: str
    services: List[str]
    config: Optional[Dict[str, Any]] = {}
    priority: str = "normal"


class GatewayResponse(BaseModel):
    """Unified response model from gateway"""
    results: Dict[str, Any]
    metadata: Dict[str, Any]
    processing_time: float
    services_called: List[str]


app = FastAPI(title="AurielAI Gateway", version="1.0.0")
service_registry = ServiceRegistry()
load_balancer = RoundRobinBalancer()
circuit_breaker = CircuitBreaker()


@app.post("/api/v1/process", response_model=GatewayResponse)
async def process_video(request: VideoProcessingRequest):
    """
    Process video through multiple AI services
    Orchestrates requests to selected services and aggregates responses
    """
    # Implementation placeholder for video processing orchestration
    pass


@app.post("/api/v1/analyze")
async def analyze_content(request: Request):
    """
    Route analysis requests to appropriate analysis services
    Handles scene detection, object tracking, emotion analysis, etc.
    """
    # Implementation placeholder for analysis routing
    pass


@app.post("/api/v1/generate")
async def generate_content(request: Request):
    """
    Route generation requests to content generation services
    Handles thumbnails, captions, descriptions, hooks, etc.
    """
    # Implementation placeholder for generation routing
    pass


@app.post("/api/v1/optimize")
async def optimize_content(request: Request):
    """
    Route optimization requests to optimization services
    Handles color correction, audio enhancement, pacing, etc.
    """
    # Implementation placeholder for optimization routing
    pass


@app.post("/api/v1/learn")
async def learning_services(request: Request):
    """
    Route requests to learning and prediction services
    Handles performance prediction, A/B testing, trend analysis, etc.
    """
    # Implementation placeholder for learning service routing
    pass


@app.get("/api/v1/services")
async def list_services():
    """Get list of available AI services with status"""
    return await service_registry.get_all_services()


@app.get("/api/v1/services/{service_name}/health")
async def check_service_health(service_name: str):
    """Check health status of specific service"""
    return await service_registry.check_health(service_name)


@app.get("/api/v1/status")
async def gateway_status():
    """Get overall gateway and service status"""
    return {
        "gateway": "healthy",
        "services": await service_registry.get_service_summary(),
        "load_balancer": load_balancer.get_stats(),
        "circuit_breaker": circuit_breaker.get_status()
    }


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "path": request.url.path}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "path": request.url.path}
    )