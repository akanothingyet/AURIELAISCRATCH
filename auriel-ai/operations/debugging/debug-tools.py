"""
Debug Tools for AurielAI Operations

Comprehensive debugging and diagnostic tools for troubleshooting system issues.
Provides real-time monitoring, log analysis, and performance profiling.
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import logging
import re
import statistics
from collections import defaultdict, deque
import aiohttp
import asyncpg
import aioredis


class DiagnosticLevel(Enum):
    BASIC = "basic"
    DETAILED = "detailed"
    COMPREHENSIVE = "comprehensive"
    DEEP = "deep"


class HealthStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


@dataclass
class ServiceHealth:
    """Health status of a service"""
    service_name: str
    status: HealthStatus
    response_time_ms: float
    error_rate: float
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    active_connections: int
    last_check: datetime
    issues: List[str]
    metrics: Dict[str, Any]


@dataclass
class PerformanceMetrics:
    """Performance metrics for analysis"""
    service_name: str
    timestamp: datetime
    request_rate: float
    avg_response_time: float
    p95_response_time: float
    p99_response_time: float
    error_rate: float
    throughput: float
    queue_depth: int
    resource_utilization: Dict[str, float]


class DebugToolkit:
    """
    Main debugging toolkit for AurielAI operations
    Provides comprehensive diagnostic capabilities
    """
    
    def __init__(self):
        self.redis_client = None
        self.db_pool = None
        self.service_registry = {}
        self.performance_history = defaultdict(deque)
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self):
        """Initialize debug toolkit"""
        self.redis_client = await aioredis.from_url("redis://localhost:6379")
        self.db_pool = await asyncpg.create_pool(
            "postgresql://user:password@localhost/aurielai"
        )
        await self._discover_services()
        
    async def _discover_services(self):
        """Discover available services"""
        # This would integrate with service discovery
        self.service_registry = {
            "api-gateway": {"host": "gateway", "port": 8000, "health_endpoint": "/health"},
            "scene-detector": {"host": "scene-detector", "port": 8001, "health_endpoint": "/health"},
            "thumbnail-generator": {"host": "thumbnail-generator", "port": 8002, "health_endpoint": "/health"},
            "processing-orchestrator": {"host": "orchestrator", "port": 8003, "health_endpoint": "/health"},
            # Add more services...
        }
    
    async def system_health_check(self, level: DiagnosticLevel = DiagnosticLevel.BASIC) -> Dict[str, Any]:
        """Perform comprehensive system health check"""
        health_results = {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_status": HealthStatus.UNKNOWN.value,
            "services": {},
            "infrastructure": {},
            "performance_summary": {},
            "issues": [],
            "recommendations": []
        }
        
        # Check service health
        service_health_results = await self._check_all_services(level)
        health_results["services"] = service_health_results
        
        # Check infrastructure health
        if level in [DiagnosticLevel.DETAILED, DiagnosticLevel.COMPREHENSIVE, DiagnosticLevel.DEEP]:
            infra_health = await self._check_infrastructure_health()
            health_results["infrastructure"] = infra_health
        
        # Performance analysis
        if level in [DiagnosticLevel.COMPREHENSIVE, DiagnosticLevel.DEEP]:
            perf_summary = await self._analyze_performance_trends()
            health_results["performance_summary"] = perf_summary
        
        # Deep system analysis
        if level == DiagnosticLevel.DEEP:
            deep_analysis = await self._deep_system_analysis()
            health_results.update(deep_analysis)
        
        # Determine overall status
        health_results["overall_status"] = self._calculate_overall_health(service_health_results)
        
        return health_results
    
    async def _check_all_services(self, level: DiagnosticLevel) -> Dict[str, Dict[str, Any]]:
        """Check health of all registered services"""
        results = {}
        
        tasks = []
        for service_name, config in self.service_registry.items():
            task = asyncio.create_task(
                self._check_service_health(service_name, config, level)
            )
            tasks.append((service_name, task))
        
        for service_name, task in tasks:
            try:
                health = await task
                results[service_name] = asdict(health)
            except Exception as e:
                results[service_name] = {
                    "service_name": service_name,
                    "status": HealthStatus.CRITICAL.value,
                    "error": str(e),
                    "last_check": datetime.utcnow().isoformat()
                }
        
        return results
    
    async def _check_service_health(
        self, 
        service_name: str, 
        config: Dict[str, Any], 
        level: DiagnosticLevel
    ) -> ServiceHealth:
        """Check health of individual service"""
        start_time = time.time()
        issues = []
        metrics = {}
        
        try:
            # Basic health check
            url = f"http://{config['host']}:{config['port']}{config['health_endpoint']}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    response_time = (time.time() - start_time) * 1000
                    
                    if response.status != 200:
                        issues.append(f"Health endpoint returned {response.status}")
                    
                    health_data = await response.json()
                    
            # Get additional metrics based on diagnostic level
            if level in [DiagnosticLevel.DETAILED, DiagnosticLevel.COMPREHENSIVE, DiagnosticLevel.DEEP]:
                metrics.update(await self._get_service_metrics(service_name, config))
            
            # Analyze performance trends
            if level in [DiagnosticLevel.COMPREHENSIVE, DiagnosticLevel.DEEP]:
                performance_issues = await self._analyze_service_performance(service_name)
                issues.extend(performance_issues)
            
            # Deep service analysis
            if level == DiagnosticLevel.DEEP:
                deep_metrics = await self._deep_service_analysis(service_name, config)
                metrics.update(deep_metrics)
            
            # Determine status
            status = self._determine_service_status(
                response_time, 
                health_data, 
                metrics, 
                issues
            )
            
            return ServiceHealth(
                service_name=service_name,
                status=status,
                response_time_ms=response_time,
                error_rate=metrics.get("error_rate", 0.0),
                cpu_usage=metrics.get("cpu_usage", 0.0),
                memory_usage=metrics.get("memory_usage", 0.0),
                disk_usage=metrics.get("disk_usage", 0.0),
                active_connections=metrics.get("active_connections", 0),
                last_check=datetime.utcnow(),
                issues=issues,
                metrics=metrics
            )
            
        except Exception as e:
            return ServiceHealth(
                service_name=service_name,
                status=HealthStatus.CRITICAL,
                response_time_ms=0.0,
                error_rate=1.0,
                cpu_usage=0.0,
                memory_usage=0.0,
                disk_usage=0.0,
                active_connections=0,
                last_check=datetime.utcnow(),
                issues=[f"Health check failed: {str(e)}"],
                metrics={}
            )
    
    async def _get_service_metrics(self, service_name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed service metrics"""
        metrics = {}
        
        try:
            # Get metrics from service metrics endpoint
            url = f"http://{config['host']}:{config['port']}/metrics"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status == 200:
                        metrics_data = await response.json()
                        metrics.update(metrics_data)
            
            # Get system metrics (would integrate with monitoring system)
            system_metrics = await self._get_system_metrics(config['host'])
            metrics.update(system_metrics)
            
        except Exception as e:
            self.logger.warning(f"Failed to get metrics for {service_name}: {str(e)}")
            
        return metrics
    
    async def _get_system_metrics(self, host: str) -> Dict[str, Any]:
        """Get system-level metrics for a host"""
        # This would integrate with monitoring system (Prometheus, etc.)
        return {
            "cpu_usage": 45.2,  # Placeholder values
            "memory_usage": 67.8,
            "disk_usage": 23.4,
            "network_io": 1024000,
            "disk_io": 512000
        }
    
    async def _check_infrastructure_health(self) -> Dict[str, Any]:
        """Check health of infrastructure components"""
        infra_health = {
            "database": await self._check_database_health(),
            "redis": await self._check_redis_health(),
            "message_queue": await self._check_message_queue_health(),
            "storage": await self._check_storage_health(),
            "network": await self._check_network_health()
        }
        
        return infra_health
    
    async def _check_database_health(self) -> Dict[str, Any]:
        """Check database health and performance"""
        try:
            start_time = time.time()
            
            async with self.db_pool.acquire() as conn:
                # Test basic connectivity
                await conn.execute("SELECT 1")
                response_time = (time.time() - start_time) * 1000
                
                # Get database stats
                stats = await conn.fetchrow("""
                    SELECT 
                        count(*) as total_connections,
                        sum(case when state = 'active' then 1 else 0 end) as active_connections
                    FROM pg_stat_activity
                """)
                
                # Check slow queries
                slow_queries = await conn.fetch("""
                    SELECT query, calls, total_time, mean_time
                    FROM pg_stat_statements 
                    WHERE mean_time > 1000 
                    ORDER BY mean_time DESC 
                    LIMIT 5
                """)
                
            return {
                "status": "healthy",
                "response_time_ms": response_time,
                "connections": dict(stats),
                "slow_queries": [dict(q) for q in slow_queries]
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }
    
    async def _check_redis_health(self) -> Dict[str, Any]:
        """Check Redis health and performance"""
        try:
            start_time = time.time()
            
            # Test basic connectivity
            await self.redis_client.ping()
            response_time = (time.time() - start_time) * 1000
            
            # Get Redis info
            info = await self.redis_client.info()
            
            return {
                "status": "healthy",
                "response_time_ms": response_time,
                "memory_usage": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "keyspace_hits": info.get("keyspace_hits"),
                "keyspace_misses": info.get("keyspace_misses")
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }
    
    async def _check_message_queue_health(self) -> Dict[str, Any]:
        """Check message queue health"""
        # Placeholder implementation
        return {
            "status": "healthy",
            "queue_depth": 42,
            "processing_rate": 150.5
        }
    
    async def _check_storage_health(self) -> Dict[str, Any]:
        """Check storage system health"""
        # Placeholder implementation
        return {
            "status": "healthy",
            "available_space_gb": 1024,
            "io_latency_ms": 5.2
        }
    
    async def _check_network_health(self) -> Dict[str, Any]:
        """Check network connectivity and performance"""
        # Placeholder implementation
        return {
            "status": "healthy",
            "latency_ms": 1.5,
            "packet_loss": 0.0
        }
    
    async def _analyze_performance_trends(self) -> Dict[str, Any]:
        """Analyze performance trends across services"""
        trends = {}
        
        for service_name in self.service_registry.keys():
            if service_name in self.performance_history:
                history = list(self.performance_history[service_name])
                if len(history) >= 2:
                    trends[service_name] = self._calculate_performance_trends(history)
        
        return trends
    
    def _calculate_performance_trends(self, metrics_history: List[PerformanceMetrics]) -> Dict[str, Any]:
        """Calculate performance trends from historical data"""
        if len(metrics_history) < 2:
            return {"trend": "insufficient_data"}
        
        # Calculate trends for key metrics
        response_times = [m.avg_response_time for m in metrics_history[-10:]]
        error_rates = [m.error_rate for m in metrics_history[-10:]]
        throughputs = [m.throughput for m in metrics_history[-10:]]
        
        return {
            "response_time_trend": self._calculate_trend(response_times),
            "error_rate_trend": self._calculate_trend(error_rates),
            "throughput_trend": self._calculate_trend(throughputs),
            "latest_metrics": asdict(metrics_history[-1])
        }
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Calculate trend direction from a series of values"""
        if len(values) < 2:
            return "stable"
        
        # Simple linear trend calculation
        recent_avg = statistics.mean(values[-3:]) if len(values) >= 3 else values[-1]
        older_avg = statistics.mean(values[:-3]) if len(values) >= 6 else values[0]
        
        change_percent = ((recent_avg - older_avg) / older_avg) if older_avg > 0 else 0
        
        if change_percent > 0.1:
            return "increasing"
        elif change_percent < -0.1:
            return "decreasing"
        else:
            return "stable"
    
    async def _deep_system_analysis(self) -> Dict[str, Any]:
        """Perform deep system analysis"""
        analysis = {
            "dependency_analysis": await self._analyze_service_dependencies(),
            "resource_bottlenecks": await self._identify_resource_bottlenecks(),
            "error_correlation": await self._analyze_error_correlations(),
            "capacity_forecast": await self._forecast_capacity_needs()
        }
        
        return analysis
    
    async def _analyze_service_dependencies(self) -> Dict[str, Any]:
        """Analyze service dependencies and failure propagation"""
        # Placeholder implementation
        return {
            "critical_path": ["api-gateway", "processing-orchestrator", "scene-detector"],
            "dependency_health": "stable",
            "failure_risk": "low"
        }
    
    async def _identify_resource_bottlenecks(self) -> Dict[str, Any]:
        """Identify current and potential resource bottlenecks"""
        # Placeholder implementation
        return {
            "cpu_bottlenecks": [],
            "memory_bottlenecks": ["scene-detector"],
            "io_bottlenecks": [],
            "network_bottlenecks": []
        }
    
    async def _analyze_error_correlations(self) -> Dict[str, Any]:
        """Analyze error patterns and correlations"""
        # Placeholder implementation
        return {
            "error_clusters": [],
            "correlation_patterns": {},
            "root_cause_candidates": []
        }
    
    async def _forecast_capacity_needs(self) -> Dict[str, Any]:
        """Forecast future capacity requirements"""
        # Placeholder implementation
        return {
            "next_7_days": "sufficient",
            "next_30_days": "monitor_closely",
            "scaling_recommendations": []
        }
    
    def _determine_service_status(
        self, 
        response_time: float, 
        health_data: Dict[str, Any],
        metrics: Dict[str, Any],
        issues: List[str]
    ) -> HealthStatus:
        """Determine overall service status"""
        if issues:
            if any("critical" in issue.lower() for issue in issues):
                return HealthStatus.CRITICAL
            elif any("error" in issue.lower() for issue in issues):
                return HealthStatus.UNHEALTHY
            else:
                return HealthStatus.DEGRADED
        
        if response_time > 5000:  # 5 seconds
            return HealthStatus.UNHEALTHY
        elif response_time > 2000:  # 2 seconds
            return HealthStatus.DEGRADED
        
        error_rate = metrics.get("error_rate", 0.0)
        if error_rate > 0.05:  # 5%
            return HealthStatus.UNHEALTHY
        elif error_rate > 0.01:  # 1%
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def _calculate_overall_health(self, service_results: Dict[str, Dict[str, Any]]) -> str:
        """Calculate overall system health"""
        statuses = [result.get("status", "unknown") for result in service_results.values()]
        
        if "critical" in statuses:
            return "critical"
        elif "unhealthy" in statuses:
            return "unhealthy"
        elif "degraded" in statuses:
            return "degraded"
        elif all(status == "healthy" for status in statuses):
            return "healthy"
        else:
            return "unknown"
    
    async def trace_request(
        self, 
        request_id: str, 
        service_path: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Trace a request through the system"""
        trace_data = {
            "request_id": request_id,
            "trace_timestamp": datetime.utcnow().isoformat(),
            "service_path": service_path or [],
            "spans": [],
            "total_duration_ms": 0.0,
            "errors": []
        }
        
        # Query distributed tracing data
        # This would integrate with tracing systems like Jaeger
        
        return trace_data
    
    async def analyze_logs(
        self, 
        service_name: Optional[str] = None,
        time_window_minutes: int = 60,
        log_level: str = "ERROR"
    ) -> Dict[str, Any]:
        """Analyze service logs for patterns and issues"""
        analysis = {
            "service": service_name,
            "time_window_minutes": time_window_minutes,
            "log_level": log_level,
            "total_entries": 0,
            "error_patterns": {},
            "frequent_errors": [],
            "timeline": [],
            "recommendations": []
        }
        
        # Log analysis would integrate with logging system
        # Placeholder implementation
        
        return analysis


# Global debug toolkit instance
debug_toolkit = DebugToolkit()