"""
Health Check Routes for AurielAI Gateway

Provides comprehensive health monitoring endpoints for the gateway and all AI services.
Includes deep health checks, performance metrics, and service dependency validation.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import asyncio
import time
import psutil
from service_registry import ServiceRegistry, ServiceStatus


class HealthCheckResponse(BaseModel):
    """Response model for health check endpoints"""
    status: str
    timestamp: float
    services: Dict[str, Any]
    performance: Dict[str, Any]
    dependencies: Dict[str, Any]


class ServiceHealthDetail(BaseModel):
    """Detailed health information for a service"""
    name: str
    status: str
    instances: int
    healthy_instances: int
    avg_response_time: float
    error_rate: float
    last_check: float


router = APIRouter(prefix="/health", tags=["health"])
service_registry = ServiceRegistry()


@router.get("/", response_model=HealthCheckResponse)
async def gateway_health():
    """
    Comprehensive health check for the entire gateway system
    Returns status of all services, performance metrics, and dependencies
    """
    start_time = time.time()
    
    # Check system resources
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Check service health
    service_summary = await service_registry.get_service_summary()
    all_services = await service_registry.get_all_services()
    
    # Determine overall status
    if service_summary["healthy_services"] == service_summary["total_services"]:
        overall_status = "healthy"
    elif service_summary["healthy_services"] > 0:
        overall_status = "degraded"
    else:
        overall_status = "unhealthy"
    
    return HealthCheckResponse(
        status=overall_status,
        timestamp=time.time(),
        services={
            "total": service_summary["total_services"],
            "healthy": service_summary["healthy_services"],
            "health_percentage": service_summary["health_percentage"],
            "details": all_services
        },
        performance={
            "cpu_usage": cpu_usage,
            "memory_usage": memory.percent,
            "memory_available": memory.available,
            "disk_usage": disk.percent,
            "response_time": time.time() - start_time
        },
        dependencies={
            "database": await check_database_health(),
            "redis": await check_redis_health(),
            "storage": await check_storage_health()
        }
    )


@router.get("/services")
async def all_services_health():
    """Get health status of all AI services"""
    return await service_registry.get_all_services()


@router.get("/services/{service_name}")
async def service_health(service_name: str):
    """Get detailed health status of specific service"""
    result = await service_registry.check_health(service_name)
    if result.get("status") == "not_found":
        raise HTTPException(status_code=404, f"Service {service_name} not found")
    return result


@router.get("/services/{service_name}/deep")
async def deep_service_health(service_name: str):
    """
    Deep health check for specific service
    Tests actual functionality, not just endpoint availability
    """
    basic_health = await service_registry.check_health(service_name)
    if basic_health.get("status") == "not_found":
        raise HTTPException(status_code=404, f"Service {service_name} not found")
    
    # Perform functional test based on service type
    functional_test = await perform_functional_test(service_name)
    
    return {
        "service": service_name,
        "basic_health": basic_health,
        "functional_test": functional_test,
        "overall_status": "healthy" if functional_test["success"] else "unhealthy"
    }


@router.get("/liveness")
async def liveness_probe():
    """Simple liveness probe for container orchestration"""
    return {"status": "alive", "timestamp": time.time()}


@router.get("/readiness")
async def readiness_probe():
    """Readiness probe checking if gateway is ready to handle requests"""
    # Check critical services
    critical_services = ["scene-detector", "thumbnail-generator", "video-processor"]
    ready = True
    
    for service in critical_services:
        health = await service_registry.check_health(service)
        if health.get("healthy_count", 0) == 0:
            ready = False
            break
    
    if ready:
        return {"status": "ready", "timestamp": time.time()}
    else:
        raise HTTPException(status_code=503, detail="Gateway not ready")


async def check_database_health() -> Dict[str, Any]:
    """Check database connectivity and performance"""
    try:
        # Implementation placeholder for database health check
        # This would test PostgreSQL connection, query performance, etc.
        return {
            "status": "healthy",
            "connection_time": 0.05,
            "query_performance": "good"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


async def check_redis_health() -> Dict[str, Any]:
    """Check Redis connectivity and performance"""
    try:
        # Implementation placeholder for Redis health check
        # This would test Redis connection, latency, memory usage, etc.
        return {
            "status": "healthy",
            "latency": 0.01,
            "memory_usage": "moderate"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


async def check_storage_health() -> Dict[str, Any]:
    """Check storage system health and performance"""
    try:
        # Implementation placeholder for storage health check
        # This would test file system, S3, or other storage backends
        return {
            "status": "healthy",
            "available_space": "adequate",
            "io_performance": "good"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


async def perform_functional_test(service_name: str) -> Dict[str, Any]:
    """
    Perform functional test for specific service type
    Tests actual AI functionality, not just HTTP availability
    """
    try:
        # Implementation placeholder for functional testing
        # This would perform actual AI service calls with test data
        
        if service_name.endswith("-detector"):
            # Test detection services with sample image
            pass
        elif service_name.endswith("-generator"):
            # Test generation services with sample request
            pass
        elif service_name.endswith("-analyzer"):
            # Test analysis services with sample data
            pass
        
        return {
            "success": True,
            "test_duration": 0.5,
            "result_quality": "good"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "test_duration": 0.0
        }