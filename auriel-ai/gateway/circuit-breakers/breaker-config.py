"""
Circuit Breaker Configuration for AurielAI Gateway

Implements circuit breaker pattern for fault tolerance and system resilience.
Provides automatic failover and recovery for AI service failures.
"""

import asyncio
import time
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum
import logging
from collections import deque


class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Circuit tripped, requests fail fast
    HALF_OPEN = "half_open"  # Testing if service recovered


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker"""
    failure_threshold: int = 5          # Failures before opening circuit
    success_threshold: int = 3          # Successes before closing from half-open
    timeout: float = 60.0              # Seconds before trying half-open
    request_volume_threshold: int = 10  # Minimum requests before evaluating
    error_rate_threshold: float = 0.5  # Error rate (0.0-1.0) to trigger opening
    monitoring_window: int = 60        # Time window for failure tracking (seconds)


class CircuitBreakerMetrics:
    """Tracks metrics for circuit breaker decisions"""
    
    def __init__(self, window_size: int = 60):
        self.window_size = window_size
        self.requests = deque()  # (timestamp, success: bool)
        self.total_requests = 0
        self.total_failures = 0
        self.consecutive_failures = 0
        self.consecutive_successes = 0
        self.last_failure_time = 0.0
        self.last_success_time = 0.0
    
    def record_request(self, success: bool):
        """Record a request outcome"""
        current_time = time.time()
        self.requests.append((current_time, success))
        self.total_requests += 1
        
        # Clean old entries outside window
        cutoff_time = current_time - self.window_size
        while self.requests and self.requests[0][0] < cutoff_time:
            self.requests.popleft()
        
        if success:
            self.consecutive_successes += 1
            self.consecutive_failures = 0
            self.last_success_time = current_time
        else:
            self.consecutive_failures += 1
            self.consecutive_successes = 0
            self.total_failures += 1
            self.last_failure_time = current_time
    
    def get_error_rate(self) -> float:
        """Get current error rate within the monitoring window"""
        if not self.requests:
            return 0.0
        
        failures = sum(1 for _, success in self.requests if not success)
        total = len(self.requests)
        
        return failures / total if total > 0 else 0.0
    
    def get_request_volume(self) -> int:
        """Get request volume in current window"""
        return len(self.requests)
    
    def reset(self):
        """Reset metrics (used when circuit closes)"""
        self.consecutive_failures = 0
        self.consecutive_successes = 0


class CircuitBreaker:
    """
    Circuit breaker implementation with configurable thresholds and recovery
    Provides fault tolerance for AI service calls
    """
    
    def __init__(self, config: CircuitBreakerConfig = None):
        self.config = config or CircuitBreakerConfig()
        self.state = CircuitState.CLOSED
        self.metrics = CircuitBreakerMetrics(self.config.monitoring_window)
        self.last_state_change = time.time()
        self.fallback_handlers: Dict[str, Callable] = {}
        self.logger = logging.getLogger(__name__)
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function call with circuit breaker protection
        Returns result or raises exception based on circuit state
        """
        # Check if circuit should remain open
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_state_change < self.config.timeout:
                # Circuit is open and timeout hasn't passed
                raise CircuitBreakerOpenException("Circuit breaker is open")
            else:
                # Timeout passed, try half-open
                self._transition_to_half_open()
        
        # Check if we should transition from half-open
        elif self.state == CircuitState.HALF_OPEN:
            if self.metrics.consecutive_successes >= self.config.success_threshold:
                self._transition_to_closed()
            elif self.metrics.consecutive_failures >= 1:
                self._transition_to_open()
        
        try:
            # Execute the function call
            start_time = time.time()
            result = await func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            # Record successful call
            self.metrics.record_request(success=True)
            
            # Log slow requests as warnings
            if execution_time > 5.0:
                self.logger.warning(
                    f"Slow request detected: {execution_time:.2f}s",
                    extra={"execution_time": execution_time, "function": func.__name__}
                )
            
            return result
            
        except Exception as e:
            # Record failed call
            self.metrics.record_request(success=False)
            
            # Check if circuit should open
            self._evaluate_circuit_state()
            
            raise e
    
    def _evaluate_circuit_state(self):
        """Evaluate whether circuit should change state based on metrics"""
        if self.state == CircuitState.CLOSED:
            # Check if we should open the circuit
            request_volume = self.metrics.get_request_volume()
            error_rate = self.metrics.get_error_rate()
            
            should_open = (
                # Consecutive failures threshold
                self.metrics.consecutive_failures >= self.config.failure_threshold or
                # Error rate threshold (with minimum volume)
                (request_volume >= self.config.request_volume_threshold and 
                 error_rate >= self.config.error_rate_threshold)
            )
            
            if should_open:
                self._transition_to_open()
    
    def _transition_to_open(self):
        """Transition circuit breaker to OPEN state"""
        self.state = CircuitState.OPEN
        self.last_state_change = time.time()
        self.logger.warning(
            "Circuit breaker opened",
            extra={
                "consecutive_failures": self.metrics.consecutive_failures,
                "error_rate": self.metrics.get_error_rate(),
                "request_volume": self.metrics.get_request_volume()
            }
        )
    
    def _transition_to_half_open(self):
        """Transition circuit breaker to HALF_OPEN state"""
        self.state = CircuitState.HALF_OPEN
        self.last_state_change = time.time()
        self.logger.info("Circuit breaker transitioning to half-open")
    
    def _transition_to_closed(self):
        """Transition circuit breaker to CLOSED state"""
        self.state = CircuitState.CLOSED
        self.last_state_change = time.time()
        self.metrics.reset()
        self.logger.info("Circuit breaker closed - service recovered")
    
    def register_fallback(self, service_name: str, fallback_handler: Callable):
        """Register a fallback handler for a specific service"""
        self.fallback_handlers[service_name] = fallback_handler
    
    async def call_with_fallback(
        self, 
        service_name: str, 
        func: Callable, 
        *args, 
        **kwargs
    ) -> Any:
        """
        Execute function call with circuit breaker and fallback protection
        """
        try:
            return await self.call(func, *args, **kwargs)
        except CircuitBreakerOpenException:
            # Circuit is open, try fallback
            if service_name in self.fallback_handlers:
                self.logger.info(f"Using fallback for service: {service_name}")
                return await self.fallback_handlers[service_name](*args, **kwargs)
            else:
                raise FallbackNotAvailableException(f"No fallback available for {service_name}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current circuit breaker status"""
        return {
            "state": self.state.value,
            "last_state_change": self.last_state_change,
            "time_since_change": time.time() - self.last_state_change,
            "metrics": {
                "total_requests": self.metrics.total_requests,
                "total_failures": self.metrics.total_failures,
                "consecutive_failures": self.metrics.consecutive_failures,
                "consecutive_successes": self.metrics.consecutive_successes,
                "current_error_rate": self.metrics.get_error_rate(),
                "current_request_volume": self.metrics.get_request_volume(),
                "last_failure_time": self.metrics.last_failure_time,
                "last_success_time": self.metrics.last_success_time
            },
            "config": {
                "failure_threshold": self.config.failure_threshold,
                "success_threshold": self.config.success_threshold,
                "timeout": self.config.timeout,
                "error_rate_threshold": self.config.error_rate_threshold,
                "request_volume_threshold": self.config.request_volume_threshold
            },
            "next_retry_time": (
                self.last_state_change + self.config.timeout 
                if self.state == CircuitState.OPEN 
                else None
            )
        }
    
    def force_open(self):
        """Manually force circuit breaker open"""
        self._transition_to_open()
        self.logger.warning("Circuit breaker manually forced open")
    
    def force_close(self):
        """Manually force circuit breaker closed"""
        self._transition_to_closed()
        self.logger.info("Circuit breaker manually forced closed")
    
    def reset(self):
        """Reset circuit breaker to initial state"""
        self.state = CircuitState.CLOSED
        self.metrics = CircuitBreakerMetrics(self.config.monitoring_window)
        self.last_state_change = time.time()
        self.logger.info("Circuit breaker reset")


class ServiceCircuitBreakerManager:
    """
    Manages circuit breakers for multiple AI services
    Provides service-specific configurations and centralized monitoring
    """
    
    def __init__(self):
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.service_configs: Dict[str, CircuitBreakerConfig] = {}
        self._load_service_configs()
    
    def _load_service_configs(self):
        """Load service-specific circuit breaker configurations"""
        # Default configurations for different service types
        self.service_configs = {
            # Analysis services - more tolerant of failures
            "scene-detector": CircuitBreakerConfig(
                failure_threshold=8, error_rate_threshold=0.6, timeout=30.0
            ),
            "object-tracking": CircuitBreakerConfig(
                failure_threshold=6, error_rate_threshold=0.5, timeout=45.0
            ),
            "face-emotion": CircuitBreakerConfig(
                failure_threshold=5, error_rate_threshold=0.4, timeout=30.0
            ),
            
            # Generation services - critical for output quality
            "thumbnail-generator": CircuitBreakerConfig(
                failure_threshold=3, error_rate_threshold=0.3, timeout=60.0
            ),
            "caption-generator": CircuitBreakerConfig(
                failure_threshold=4, error_rate_threshold=0.3, timeout=45.0
            ),
            "description-generator": CircuitBreakerConfig(
                failure_threshold=4, error_rate_threshold=0.35, timeout=45.0
            ),
            
            # Optimization services - quality dependent
            "color-correction": CircuitBreakerConfig(
                failure_threshold=5, error_rate_threshold=0.4, timeout=30.0
            ),
            "audio-enhancement": CircuitBreakerConfig(
                failure_threshold=6, error_rate_threshold=0.45, timeout=30.0
            ),
            
            # Learning services - prediction failures are less critical
            "performance-predictor": CircuitBreakerConfig(
                failure_threshold=10, error_rate_threshold=0.7, timeout=20.0
            ),
            "trend-analyzer": CircuitBreakerConfig(
                failure_threshold=8, error_rate_threshold=0.6, timeout=25.0
            )
        }
    
    def get_circuit_breaker(self, service_name: str) -> CircuitBreaker:
        """Get circuit breaker for specific service"""
        if service_name not in self.circuit_breakers:
            config = self.service_configs.get(
                service_name, 
                CircuitBreakerConfig()  # Default config
            )
            self.circuit_breakers[service_name] = CircuitBreaker(config)
        
        return self.circuit_breakers[service_name]
    
    async def call_service(
        self, 
        service_name: str, 
        func: Callable, 
        *args, 
        **kwargs
    ) -> Any:
        """Execute service call with circuit breaker protection"""
        circuit_breaker = self.get_circuit_breaker(service_name)
        return await circuit_breaker.call(func, *args, **kwargs)
    
    async def call_service_with_fallback(
        self, 
        service_name: str, 
        func: Callable, 
        *args, 
        **kwargs
    ) -> Any:
        """Execute service call with circuit breaker and fallback protection"""
        circuit_breaker = self.get_circuit_breaker(service_name)
        return await circuit_breaker.call_with_fallback(service_name, func, *args, **kwargs)
    
    def register_fallback(self, service_name: str, fallback_handler: Callable):
        """Register fallback handler for a service"""
        circuit_breaker = self.get_circuit_breaker(service_name)
        circuit_breaker.register_fallback(service_name, fallback_handler)
    
    def get_all_statuses(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all circuit breakers"""
        return {
            service_name: breaker.get_status()
            for service_name, breaker in self.circuit_breakers.items()
        }
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get overall system health based on circuit breaker states"""
        all_statuses = self.get_all_statuses()
        
        open_circuits = sum(1 for status in all_statuses.values() if status["state"] == "open")
        half_open_circuits = sum(1 for status in all_statuses.values() if status["state"] == "half_open")
        closed_circuits = sum(1 for status in all_statuses.values() if status["state"] == "closed")
        
        total_circuits = len(all_statuses)
        
        if total_circuits == 0:
            health_score = 100
        else:
            health_score = (closed_circuits / total_circuits) * 100
        
        return {
            "health_score": health_score,
            "total_services": total_circuits,
            "open_circuits": open_circuits,
            "half_open_circuits": half_open_circuits,
            "closed_circuits": closed_circuits,
            "status": (
                "healthy" if health_score >= 80 else
                "degraded" if health_score >= 60 else
                "unhealthy"
            )
        }


# Custom exceptions
class CircuitBreakerOpenException(Exception):
    """Raised when circuit breaker is open"""
    pass


class FallbackNotAvailableException(Exception):
    """Raised when no fallback is available"""
    pass


# Global circuit breaker manager
circuit_breaker_manager = ServiceCircuitBreakerManager()