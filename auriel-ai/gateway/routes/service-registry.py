"""
Service Registry for AurielAI Gateway

Manages registration, discovery, and health monitoring of 50+ AI services.
Provides dynamic service discovery, health checks, and load balancing decisions.
"""

import asyncio
import httpx
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import time


class ServiceStatus(Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"
    MAINTENANCE = "maintenance"


@dataclass
class ServiceInstance:
    """Represents a single AI service instance"""
    name: str
    host: str
    port: int
    status: ServiceStatus
    last_health_check: float
    response_time: float
    error_count: int
    category: str  # analysis, generation, optimization, etc.


class ServiceRegistry:
    """
    Manages registration and discovery of AI services
    Provides health monitoring and load balancing capabilities
    """
    
    def __init__(self):
        self.services: Dict[str, List[ServiceInstance]] = {}
        self.health_check_interval = 30  # seconds
        self.health_check_timeout = 5  # seconds
        self._running = False
    
    async def register_service(self, service: ServiceInstance):
        """Register a new service instance"""
        if service.name not in self.services:
            self.services[service.name] = []
        
        # Remove existing instance with same host:port
        self.services[service.name] = [
            s for s in self.services[service.name] 
            if not (s.host == service.host and s.port == service.port)
        ]
        
        self.services[service.name].append(service)
    
    async def deregister_service(self, service_name: str, host: str, port: int):
        """Deregister a service instance"""
        if service_name in self.services:
            self.services[service_name] = [
                s for s in self.services[service_name]
                if not (s.host == host and s.port == port)
            ]
    
    async def get_healthy_service(self, service_name: str) -> Optional[ServiceInstance]:
        """Get a healthy instance of the requested service"""
        if service_name not in self.services:
            return None
        
        healthy_services = [
            s for s in self.services[service_name]
            if s.status == ServiceStatus.HEALTHY
        ]
        
        if not healthy_services:
            return None
        
        # Return service with lowest error count and fastest response time
        return min(healthy_services, key=lambda s: (s.error_count, s.response_time))
    
    async def get_all_services(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get all registered services with their status"""
        result = {}
        for service_name, instances in self.services.items():
            result[service_name] = [
                {
                    "host": instance.host,
                    "port": instance.port,
                    "status": instance.status.value,
                    "response_time": instance.response_time,
                    "error_count": instance.error_count,
                    "category": instance.category
                }
                for instance in instances
            ]
        return result
    
    async def check_health(self, service_name: str) -> Dict[str, Any]:
        """Check health of specific service"""
        if service_name not in self.services:
            return {"service": service_name, "status": "not_found"}
        
        instances = self.services[service_name]
        health_results = []
        
        for instance in instances:
            try:
                start_time = time.time()
                async with httpx.AsyncClient(timeout=self.health_check_timeout) as client:
                    response = await client.get(f"http://{instance.host}:{instance.port}/health")
                    
                response_time = time.time() - start_time
                
                if response.status_code == 200:
                    instance.status = ServiceStatus.HEALTHY
                    instance.response_time = response_time
                    instance.error_count = max(0, instance.error_count - 1)
                else:
                    instance.status = ServiceStatus.UNHEALTHY
                    instance.error_count += 1
                    
            except Exception:
                instance.status = ServiceStatus.UNHEALTHY
                instance.error_count += 1
            
            instance.last_health_check = time.time()
            
            health_results.append({
                "host": instance.host,
                "port": instance.port,
                "status": instance.status.value,
                "response_time": instance.response_time,
                "error_count": instance.error_count
            })
        
        return {
            "service": service_name,
            "instances": health_results,
            "healthy_count": sum(1 for r in health_results if r["status"] == "healthy")
        }
    
    async def get_service_summary(self) -> Dict[str, Any]:
        """Get summary of all services health status"""
        total_services = len(self.services)
        healthy_services = 0
        total_instances = 0
        healthy_instances = 0
        
        for service_name, instances in self.services.items():
            service_healthy = any(i.status == ServiceStatus.HEALTHY for i in instances)
            if service_healthy:
                healthy_services += 1
            
            total_instances += len(instances)
            healthy_instances += sum(1 for i in instances if i.status == ServiceStatus.HEALTHY)
        
        return {
            "total_services": total_services,
            "healthy_services": healthy_services,
            "total_instances": total_instances,
            "healthy_instances": healthy_instances,
            "health_percentage": (healthy_instances / total_instances * 100) if total_instances > 0 else 0
        }
    
    async def start_health_monitoring(self):
        """Start background health monitoring"""
        self._running = True
        while self._running:
            for service_name in self.services.keys():
                await self.check_health(service_name)
            await asyncio.sleep(self.health_check_interval)
    
    def stop_health_monitoring(self):
        """Stop background health monitoring"""
        self._running = False


# Service discovery helpers
async def discover_services() -> List[ServiceInstance]:
    """
    Auto-discover AI services from Docker network or configuration
    Returns list of discovered service instances
    """
    # Implementation placeholder for service discovery
    # This would integrate with Docker API or k8s service discovery
    pass


async def load_service_config() -> Dict[str, Any]:
    """
    Load service configuration from config files
    Returns service definitions and health check settings
    """
    # Implementation placeholder for config loading
    pass