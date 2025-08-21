"""
Least Connections Load Balancer for AurielAI Gateway

Implements least-connections load balancing with dynamic weight adjustment.
Routes requests to the instance with fewest active connections.
"""

import asyncio
import time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict
import heapq


@dataclass
class ConnectionMetrics:
    """Tracks connection metrics for an instance"""
    active_connections: int = 0
    total_requests: int = 0
    completed_requests: int = 0
    failed_requests: int = 0
    avg_response_time: float = 0.0
    last_request_time: float = 0.0


class LeastConnectionsBalancer:
    """
    Least-connections load balancer with intelligent instance selection
    Considers connection count, response time, and success rate
    """
    
    def __init__(self):
        self.services: Dict[str, List] = {}  # service_name -> [ServiceInstance]
        self.metrics: Dict[str, Dict[str, ConnectionMetrics]] = {}  # service -> {instance_key -> metrics}
        self.connection_history: Dict[str, List[Tuple[float, int]]] = {}  # Rolling window
        self.window_size = 300  # 5 minutes of history
        self.weight_factors = {
            "connection_weight": 0.4,
            "response_time_weight": 0.3,
            "success_rate_weight": 0.3
        }
    
    def register_service_instances(self, service_name: str, instances: List):
        """Register service instances for load balancing"""
        self.services[service_name] = instances
        self.metrics[service_name] = {}
        self.connection_history[service_name] = []
        
        # Initialize metrics for each instance
        for instance in instances:
            instance_key = f"{instance.host}:{instance.port}"
            self.metrics[service_name][instance_key] = ConnectionMetrics()
    
    async def get_least_connected_instance(self, service_name: str):
        """
        Get instance with least connections using weighted scoring
        Considers connections, response time, and success rate
        """
        if service_name not in self.services:
            return None
        
        instances = self.services[service_name]
        healthy_instances = [
            inst for inst in instances 
            if hasattr(inst, 'health') and inst.health.value in ['healthy', 'degraded']
        ]
        
        if not healthy_instances:
            # Fallback to all instances if none are healthy
            healthy_instances = instances
        
        if not healthy_instances:
            return None
        
        # Calculate weighted scores for each instance
        scored_instances = []
        
        for instance in healthy_instances:
            instance_key = f"{instance.host}:{instance.port}"
            metrics = self.metrics[service_name].get(instance_key, ConnectionMetrics())
            
            score = self._calculate_instance_score(instance, metrics)
            scored_instances.append((score, instance))
        
        # Sort by score (lower is better)
        scored_instances.sort(key=lambda x: x[0])
        
        return scored_instances[0][1] if scored_instances else None
    
    def _calculate_instance_score(self, instance, metrics: ConnectionMetrics) -> float:
        """
        Calculate weighted score for instance selection
        Lower score = better choice
        """
        # Base score from active connections
        connection_score = metrics.active_connections
        
        # Response time penalty (normalize to 0-10 scale)
        response_time_score = min(10, metrics.avg_response_time)
        
        # Success rate bonus (invert so lower is better)
        if metrics.total_requests > 0:
            success_rate = metrics.completed_requests / metrics.total_requests
            success_rate_score = (1.0 - success_rate) * 10
        else:
            success_rate_score = 5.0  # Neutral score for new instances
        
        # Weight the components
        weighted_score = (
            connection_score * self.weight_factors["connection_weight"] +
            response_time_score * self.weight_factors["response_time_weight"] +
            success_rate_score * self.weight_factors["success_rate_weight"]
        )
        
        # Apply additional penalties
        
        # Penalty for instances at capacity
        if hasattr(instance, 'max_connections') and metrics.active_connections >= instance.max_connections:
            weighted_score += 1000  # Heavy penalty
        
        # Penalty for high error rates
        if metrics.total_requests > 10:
            error_rate = metrics.failed_requests / metrics.total_requests
            if error_rate > 0.1:  # More than 10% errors
                weighted_score += error_rate * 50
        
        # Bonus for recently idle instances
        current_time = time.time()
        if current_time - metrics.last_request_time > 60:  # Idle for 1 minute
            weighted_score *= 0.9  # 10% bonus
        
        return weighted_score
    
    async def start_connection(self, service_name: str, instance) -> str:
        """
        Start a connection to an instance and return connection ID
        """
        instance_key = f"{instance.host}:{instance.port}"
        connection_id = f"{service_name}:{instance_key}:{time.time()}"
        
        if service_name in self.metrics and instance_key in self.metrics[service_name]:
            metrics = self.metrics[service_name][instance_key]
            metrics.active_connections += 1
            metrics.total_requests += 1
            metrics.last_request_time = time.time()
            
            # Update connection history
            self._update_connection_history(service_name, metrics.active_connections)
        
        return connection_id
    
    async def end_connection(
        self, 
        service_name: str, 
        instance, 
        connection_id: str,
        success: bool = True,
        response_time: Optional[float] = None
    ):
        """
        End a connection and update metrics
        """
        instance_key = f"{instance.host}:{instance.port}"
        
        if service_name in self.metrics and instance_key in self.metrics[service_name]:
            metrics = self.metrics[service_name][instance_key]
            metrics.active_connections = max(0, metrics.active_connections - 1)
            
            if success:
                metrics.completed_requests += 1
            else:
                metrics.failed_requests += 1
            
            # Update average response time
            if response_time is not None:
                if metrics.avg_response_time == 0:
                    metrics.avg_response_time = response_time
                else:
                    # Exponential moving average
                    metrics.avg_response_time = (
                        metrics.avg_response_time * 0.7 + response_time * 0.3
                    )
    
    def _update_connection_history(self, service_name: str, connection_count: int):
        """Update rolling window of connection history"""
        current_time = time.time()
        
        if service_name not in self.connection_history:
            self.connection_history[service_name] = []
        
        history = self.connection_history[service_name]
        history.append((current_time, connection_count))
        
        # Remove old entries (older than window_size seconds)
        cutoff_time = current_time - self.window_size
        self.connection_history[service_name] = [
            (t, count) for t, count in history if t > cutoff_time
        ]
    
    def get_connection_stats(self, service_name: str) -> Dict[str, any]:
        """Get connection statistics for a service"""
        if service_name not in self.services:
            return {"error": "Service not found"}
        
        instances = self.services[service_name]
        service_metrics = self.metrics.get(service_name, {})
        
        total_active = 0
        total_requests = 0
        total_completed = 0
        total_failed = 0
        instance_stats = []
        
        for instance in instances:
            instance_key = f"{instance.host}:{instance.port}"
            metrics = service_metrics.get(instance_key, ConnectionMetrics())
            
            total_active += metrics.active_connections
            total_requests += metrics.total_requests
            total_completed += metrics.completed_requests
            total_failed += metrics.failed_requests
            
            instance_stats.append({
                "host": instance.host,
                "port": instance.port,
                "active_connections": metrics.active_connections,
                "total_requests": metrics.total_requests,
                "completed_requests": metrics.completed_requests,
                "failed_requests": metrics.failed_requests,
                "success_rate": (
                    metrics.completed_requests / metrics.total_requests 
                    if metrics.total_requests > 0 else 0
                ),
                "avg_response_time": metrics.avg_response_time,
                "last_request_time": metrics.last_request_time,
                "score": self._calculate_instance_score(instance, metrics)
            })
        
        # Sort by current score
        instance_stats.sort(key=lambda x: x["score"])
        
        return {
            "service": service_name,
            "total_active_connections": total_active,
            "total_requests": total_requests,
            "total_completed": total_completed,
            "total_failed": total_failed,
            "overall_success_rate": (
                total_completed / total_requests if total_requests > 0 else 0
            ),
            "instances": instance_stats,
            "connection_distribution": self._get_connection_distribution(service_name)
        }
    
    def _get_connection_distribution(self, service_name: str) -> Dict[str, any]:
        """Get connection distribution analysis"""
        if service_name not in self.connection_history:
            return {}
        
        history = self.connection_history[service_name]
        if not history:
            return {}
        
        connection_counts = [count for _, count in history]
        
        return {
            "current_connections": connection_counts[-1] if connection_counts else 0,
            "peak_connections": max(connection_counts) if connection_counts else 0,
            "avg_connections": sum(connection_counts) / len(connection_counts) if connection_counts else 0,
            "connection_trend": self._calculate_trend(connection_counts),
            "history_points": len(connection_counts)
        }
    
    def _calculate_trend(self, values: List[int]) -> str:
        """Calculate trend direction for connection counts"""
        if len(values) < 2:
            return "stable"
        
        # Compare recent values to older values
        recent_avg = sum(values[-10:]) / min(10, len(values[-10:]))
        older_avg = sum(values[:-10]) / max(1, len(values[:-10])) if len(values) > 10 else recent_avg
        
        if recent_avg > older_avg * 1.2:
            return "increasing"
        elif recent_avg < older_avg * 0.8:
            return "decreasing"
        else:
            return "stable"
    
    async def get_optimal_instance_with_prediction(self, service_name: str):
        """
        Get optimal instance with load prediction
        Considers future load based on current trends
        """
        base_instance = await self.get_least_connected_instance(service_name)
        
        if not base_instance or service_name not in self.services:
            return base_instance
        
        # Analyze current load trends
        distribution = self._get_connection_distribution(service_name)
        trend = distribution.get("connection_trend", "stable")
        
        # If load is increasing rapidly, prefer instances with more capacity
        if trend == "increasing":
            instances = self.services[service_name]
            capacity_instances = []
            
            for instance in instances:
                instance_key = f"{instance.host}:{instance.port}"
                metrics = self.metrics[service_name].get(instance_key, ConnectionMetrics())
                
                # Calculate remaining capacity
                max_conn = getattr(instance, 'max_connections', 100)
                remaining_capacity = max_conn - metrics.active_connections
                capacity_score = remaining_capacity / max_conn
                
                capacity_instances.append((capacity_score, instance))
            
            # Sort by remaining capacity (higher is better)
            capacity_instances.sort(key=lambda x: x[0], reverse=True)
            
            # Return instance with highest capacity if significantly better
            if capacity_instances and capacity_instances[0][0] > 0.7:  # 70% capacity available
                return capacity_instances[0][1]
        
        return base_instance
    
    async def rebalance_connections(self, service_name: str) -> Dict[str, any]:
        """
        Analyze and suggest connection rebalancing
        Returns recommendations for better load distribution
        """
        if service_name not in self.services:
            return {"error": "Service not found"}
        
        stats = self.get_connection_stats(service_name)
        instances = stats["instances"]
        
        if not instances:
            return {"recommendation": "No instances available"}
        
        # Analyze distribution
        connection_counts = [inst["active_connections"] for inst in instances]
        avg_connections = sum(connection_counts) / len(connection_counts)
        
        overloaded = [
            inst for inst in instances 
            if inst["active_connections"] > avg_connections * 1.5
        ]
        
        underloaded = [
            inst for inst in instances 
            if inst["active_connections"] < avg_connections * 0.5
        ]
        
        recommendations = []
        
        if overloaded:
            recommendations.append({
                "type": "scale_up",
                "message": f"{len(overloaded)} instances are overloaded",
                "affected_instances": [f"{inst['host']}:{inst['port']}" for inst in overloaded]
            })
        
        if underloaded and len(instances) > 2:
            recommendations.append({
                "type": "scale_down", 
                "message": f"{len(underloaded)} instances are underutilized",
                "affected_instances": [f"{inst['host']}:{inst['port']}" for inst in underloaded]
            })
        
        # Check for performance issues
        slow_instances = [
            inst for inst in instances 
            if inst["avg_response_time"] > 2.0  # 2 second threshold
        ]
        
        if slow_instances:
            recommendations.append({
                "type": "performance_issue",
                "message": f"{len(slow_instances)} instances have high response times",
                "affected_instances": [f"{inst['host']}:{inst['port']}" for inst in slow_instances]
            })
        
        return {
            "current_distribution": {
                "total_connections": sum(connection_counts),
                "avg_per_instance": avg_connections,
                "max_connections": max(connection_counts) if connection_counts else 0,
                "min_connections": min(connection_counts) if connection_counts else 0
            },
            "recommendations": recommendations,
            "balance_score": self._calculate_balance_score(connection_counts)
        }
    
    def _calculate_balance_score(self, connection_counts: List[int]) -> float:
        """
        Calculate load balance score (0-100, higher is better balanced)
        """
        if not connection_counts or len(connection_counts) == 1:
            return 100.0
        
        avg = sum(connection_counts) / len(connection_counts)
        if avg == 0:
            return 100.0  # Perfect balance when no load
        
        # Calculate coefficient of variation
        variance = sum((count - avg) ** 2 for count in connection_counts) / len(connection_counts)
        std_dev = variance ** 0.5
        cv = std_dev / avg if avg > 0 else 0
        
        # Convert to 0-100 scale (lower CV = higher score)
        balance_score = max(0, 100 - (cv * 100))
        
        return min(100, balance_score)


# Global least-connections balancer instance
least_connections_balancer = LeastConnectionsBalancer()