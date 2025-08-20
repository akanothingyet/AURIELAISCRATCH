"""
Round Robin Load Balancer for AurielAI Gateway

Implements round-robin load balancing with health checking and weighted distribution.
Provides fair distribution of requests across multiple AI service instances.
"""

import asyncio
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import time
import random


class ServiceHealth(Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy" 
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


@dataclass
class ServiceInstance:
    """Represents a service instance for load balancing"""
    host: str
    port: int
    weight: int = 1
    health: ServiceHealth = ServiceHealth.UNKNOWN
    current_connections: int = 0
    max_connections: int = 100
    response_time: float = 0.0
    error_count: int = 0
    last_health_check: float = 0.0


class RoundRobinBalancer:
    """
    Round-robin load balancer with health checking and weighted distribution
    Supports multiple load balancing algorithms and automatic failover
    """
    
    def __init__(self):
        self.services: Dict[str, List[ServiceInstance]] = {}
        self.current_index: Dict[str, int] = {}
        self.health_check_interval = 30  # seconds
        self.max_retries = 3
        self.retry_delay = 1.0
        self._monitoring_task = None
        self._stats = {
            "total_requests": 0,
            "failed_requests": 0,
            "service_distribution": {}
        }
    
    def register_service(self, service_name: str, instances: List[ServiceInstance]):
        """Register service instances for load balancing"""
        self.services[service_name] = instances
        self.current_index[service_name] = 0
        self._stats["service_distribution"][service_name] = {
            "total_requests": 0,
            "instance_distribution": {f"{inst.host}:{inst.port}": 0 for inst in instances}
        }
    
    def deregister_service(self, service_name: str):
        """Deregister service from load balancer"""
        if service_name in self.services:
            del self.services[service_name]
            del self.current_index[service_name]
            if service_name in self._stats["service_distribution"]:
                del self._stats["service_distribution"][service_name]
    
    async def get_next_instance(self, service_name: str) -> Optional[ServiceInstance]:
        """
        Get next service instance using round-robin with health checking
        Returns None if no healthy instances available
        """
        if service_name not in self.services:
            return None
        
        instances = self.services[service_name]
        if not instances:
            return None
        
        # Filter healthy instances
        healthy_instances = [
            inst for inst in instances 
            if inst.health in [ServiceHealth.HEALTHY, ServiceHealth.DEGRADED]
            and inst.current_connections < inst.max_connections
        ]
        
        if not healthy_instances:
            # Try to find any available instance as fallback
            available_instances = [
                inst for inst in instances 
                if inst.current_connections < inst.max_connections
            ]
            if not available_instances:
                return None
            healthy_instances = available_instances
        
        # Apply weighted round-robin
        return self._weighted_round_robin(service_name, healthy_instances)
    
    def _weighted_round_robin(
        self, 
        service_name: str, 
        instances: List[ServiceInstance]
    ) -> ServiceInstance:
        """Apply weighted round-robin selection"""
        if not instances:
            return None
        
        # Create weighted list
        weighted_instances = []
        for instance in instances:
            # Adjust weight based on health and performance
            effective_weight = instance.weight
            
            if instance.health == ServiceHealth.DEGRADED:
                effective_weight = max(1, effective_weight // 2)
            
            # Reduce weight for high response times
            if instance.response_time > 2.0:  # 2 second threshold
                effective_weight = max(1, effective_weight // 2)
            
            # Add instances according to their weight
            weighted_instances.extend([instance] * effective_weight)
        
        if not weighted_instances:
            return instances[0]  # Fallback
        
        # Round-robin through weighted list
        current_idx = self.current_index[service_name]
        selected = weighted_instances[current_idx % len(weighted_instances)]
        
        # Update index
        self.current_index[service_name] = (current_idx + 1) % len(weighted_instances)
        
        # Update statistics
        self._update_stats(service_name, selected)
        
        return selected
    
    def _update_stats(self, service_name: str, instance: ServiceInstance):
        """Update load balancing statistics"""
        self._stats["total_requests"] += 1
        
        if service_name in self._stats["service_distribution"]:
            self._stats["service_distribution"][service_name]["total_requests"] += 1
            instance_key = f"{instance.host}:{instance.port}"
            if instance_key in self._stats["service_distribution"][service_name]["instance_distribution"]:
                self._stats["service_distribution"][service_name]["instance_distribution"][instance_key] += 1
    
    async def mark_instance_busy(self, service_name: str, instance: ServiceInstance):
        """Mark instance as busy (increment connection count)"""
        if service_name in self.services:
            for inst in self.services[service_name]:
                if inst.host == instance.host and inst.port == instance.port:
                    inst.current_connections += 1
                    break
    
    async def mark_instance_free(self, service_name: str, instance: ServiceInstance):
        """Mark instance as free (decrement connection count)"""
        if service_name in self.services:
            for inst in self.services[service_name]:
                if inst.host == instance.host and inst.port == instance.port:
                    inst.current_connections = max(0, inst.current_connections - 1)
                    break
    
    async def report_instance_error(self, service_name: str, instance: ServiceInstance):
        """Report error for instance (affects health scoring)"""
        if service_name in self.services:
            for inst in self.services[service_name]:
                if inst.host == instance.host and inst.port == instance.port:
                    inst.error_count += 1
                    
                    # Mark as unhealthy if too many errors
                    if inst.error_count > 5:
                        inst.health = ServiceHealth.UNHEALTHY
                    elif inst.error_count > 2:
                        inst.health = ServiceHealth.DEGRADED
                    
                    break
        
        self._stats["failed_requests"] += 1
    
    async def report_instance_success(
        self, 
        service_name: str, 
        instance: ServiceInstance, 
        response_time: float
    ):
        """Report successful request (updates performance metrics)"""
        if service_name in self.services:
            for inst in self.services[service_name]:
                if inst.host == instance.host and inst.port == instance.port:
                    # Update response time (exponential moving average)
                    inst.response_time = inst.response_time * 0.8 + response_time * 0.2
                    
                    # Reduce error count on success
                    inst.error_count = max(0, inst.error_count - 1)
                    
                    # Update health status
                    if inst.error_count == 0 and inst.response_time < 3.0:
                        inst.health = ServiceHealth.HEALTHY
                    elif inst.error_count <= 2:
                        inst.health = ServiceHealth.DEGRADED
                    
                    break
    
    async def health_check_instance(self, instance: ServiceInstance) -> ServiceHealth:
        """Perform health check on service instance"""
        try:
            import httpx
            start_time = time.time()
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"http://{instance.host}:{instance.port}/health")
                response_time = time.time() - start_time
                
                if response.status_code == 200:
                    instance.response_time = instance.response_time * 0.7 + response_time * 0.3
                    instance.last_health_check = time.time()
                    
                    if response_time < 1.0:
                        return ServiceHealth.HEALTHY
                    elif response_time < 3.0:
                        return ServiceHealth.DEGRADED
                    else:
                        return ServiceHealth.UNHEALTHY
                else:
                    return ServiceHealth.UNHEALTHY
                    
        except Exception:
            return ServiceHealth.UNHEALTHY
    
    async def start_health_monitoring(self):
        """Start background health monitoring for all instances"""
        async def monitor():
            while True:
                await asyncio.sleep(self.health_check_interval)
                
                for service_name, instances in self.services.items():
                    for instance in instances:
                        health = await self.health_check_instance(instance)
                        instance.health = health
        
        self._monitoring_task = asyncio.create_task(monitor())
    
    def stop_health_monitoring(self):
        """Stop background health monitoring"""
        if self._monitoring_task:
            self._monitoring_task.cancel()
            self._monitoring_task = None
    
    def get_stats(self) -> Dict[str, any]:
        """Get load balancing statistics"""
        return {
            "total_requests": self._stats["total_requests"],
            "failed_requests": self._stats["failed_requests"],
            "success_rate": (
                (self._stats["total_requests"] - self._stats["failed_requests"]) 
                / self._stats["total_requests"]
            ) if self._stats["total_requests"] > 0 else 0,
            "service_distribution": self._stats["service_distribution"],
            "active_services": len(self.services),
            "total_instances": sum(len(instances) for instances in self.services.values()),
            "healthy_instances": sum(
                1 for instances in self.services.values() 
                for inst in instances 
                if inst.health == ServiceHealth.HEALTHY
            )
        }
    
    def get_service_status(self, service_name: str) -> Dict[str, any]:
        """Get status of specific service"""
        if service_name not in self.services:
            return {"error": "Service not found"}
        
        instances = self.services[service_name]
        
        return {
            "service": service_name,
            "total_instances": len(instances),
            "healthy_instances": sum(1 for inst in instances if inst.health == ServiceHealth.HEALTHY),
            "degraded_instances": sum(1 for inst in instances if inst.health == ServiceHealth.DEGRADED),
            "unhealthy_instances": sum(1 for inst in instances if inst.health == ServiceHealth.UNHEALTHY),
            "current_connections": sum(inst.current_connections for inst in instances),
            "max_connections": sum(inst.max_connections for inst in instances),
            "avg_response_time": sum(inst.response_time for inst in instances) / len(instances) if instances else 0,
            "instances": [
                {
                    "host": inst.host,
                    "port": inst.port,
                    "health": inst.health.value,
                    "weight": inst.weight,
                    "current_connections": inst.current_connections,
                    "response_time": inst.response_time,
                    "error_count": inst.error_count
                }
                for inst in instances
            ]
        }
    
    async def execute_with_retry(
        self, 
        service_name: str, 
        request_func, 
        *args, 
        **kwargs
    ):
        """
        Execute request with automatic retry and failover
        Tries multiple instances if one fails
        """
        last_exception = None
        
        for attempt in range(self.max_retries):
            instance = await self.get_next_instance(service_name)
            if not instance:
                raise Exception(f"No available instances for service: {service_name}")
            
            try:
                await self.mark_instance_busy(service_name, instance)
                start_time = time.time()
                
                # Execute request
                result = await request_func(instance, *args, **kwargs)
                
                response_time = time.time() - start_time
                await self.report_instance_success(service_name, instance, response_time)
                await self.mark_instance_free(service_name, instance)
                
                return result
                
            except Exception as e:
                last_exception = e
                await self.report_instance_error(service_name, instance)
                await self.mark_instance_free(service_name, instance)
                
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
        
        # All retries failed
        raise last_exception or Exception(f"All retries failed for service: {service_name}")


# Global round-robin balancer instance
round_robin_balancer = RoundRobinBalancer()