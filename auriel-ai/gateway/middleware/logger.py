"""
Logging Middleware for AurielAI Gateway

Provides comprehensive request/response logging with elite client tracking,
performance metrics, and security event monitoring.
"""

import json
import time
import uuid
from typing import Dict, Any, Optional
from fastapi import Request, Response
import logging
import structlog
from datetime import datetime
import asyncio


class EliteLogConfig:
    """Logging configuration for elite clients"""
    
    # Log levels for different client tiers
    TIER_LOG_LEVELS = {
        "platinum": "DEBUG",
        "gold": "INFO", 
        "silver": "INFO",
        "trial": "WARNING"
    }
    
    # Sensitive fields to mask in logs
    SENSITIVE_FIELDS = [
        "password", "api_key", "token", "authorization",
        "credit_card", "ssn", "personal_id"
    ]
    
    # Performance thresholds for alerts
    PERFORMANCE_THRESHOLDS = {
        "slow_request": 5.0,  # seconds
        "very_slow_request": 10.0,  # seconds
        "error_rate_threshold": 0.05  # 5%
    }


class StructuredLogger:
    """
    Structured logger with JSON output and client context
    Provides comprehensive logging for elite client requests
    """
    
    def __init__(self):
        # Configure structlog
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                self._mask_sensitive_data,
                structlog.processors.JSONRenderer()
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
        
        self.logger = structlog.get_logger(__name__)
        self.request_metrics = {}
    
    def _mask_sensitive_data(self, logger, method_name, event_dict):
        """Mask sensitive data in log entries"""
        def mask_dict(d):
            if isinstance(d, dict):
                return {
                    k: "***MASKED***" if k.lower() in EliteLogConfig.SENSITIVE_FIELDS 
                    else mask_dict(v) if isinstance(v, (dict, list)) else v
                    for k, v in d.items()
                }
            elif isinstance(d, list):
                return [mask_dict(item) for item in d]
            return d
        
        return mask_dict(event_dict)
    
    def log_request_start(self, request: Request, client_context: Dict[str, Any]) -> str:
        """Log request start with client context"""
        request_id = str(uuid.uuid4())
        
        self.logger.info(
            "Request started",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            query_params=dict(request.query_params),
            client_ip=request.client.host,
            user_agent=request.headers.get("user-agent", "unknown"),
            client_tier=client_context.get("tier"),
            client_id=client_context.get("client_id"),
            processing_priority=client_context.get("processing_priority"),
            timestamp=datetime.utcnow().isoformat()
        )
        
        # Store request start time for performance tracking
        self.request_metrics[request_id] = {
            "start_time": time.time(),
            "client_tier": client_context.get("tier"),
            "path": request.url.path
        }
        
        return request_id
    
    def log_request_end(self, request_id: str, response: Response, 
                       client_context: Dict[str, Any], additional_data: Dict[str, Any] = None):
        """Log request completion with performance metrics"""
        metrics = self.request_metrics.pop(request_id, {})
        start_time = metrics.get("start_time", time.time())
        duration = time.time() - start_time
        
        # Determine log level based on performance and status
        log_level = "info"
        if response.status_code >= 500:
            log_level = "error"
        elif response.status_code >= 400:
            log_level = "warning"
        elif duration > EliteLogConfig.PERFORMANCE_THRESHOLDS["very_slow_request"]:
            log_level = "warning"
        elif duration > EliteLogConfig.PERFORMANCE_THRESHOLDS["slow_request"]:
            log_level = "info"
        
        log_data = {
            "request_id": request_id,
            "status_code": response.status_code,
            "duration_seconds": round(duration, 3),
            "client_tier": client_context.get("tier"),
            "client_id": client_context.get("client_id"),
            "response_size": response.headers.get("content-length", "unknown"),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if additional_data:
            log_data.update(additional_data)
        
        getattr(self.logger, log_level)("Request completed", **log_data)
        
        # Alert on performance issues
        if duration > EliteLogConfig.PERFORMANCE_THRESHOLDS["very_slow_request"]:
            self.logger.warning(
                "Very slow request detected",
                request_id=request_id,
                duration=duration,
                threshold=EliteLogConfig.PERFORMANCE_THRESHOLDS["very_slow_request"]
            )
    
    def log_service_call(self, request_id: str, service_name: str, 
                        duration: float, success: bool, response_data: Dict[str, Any] = None):
        """Log AI service calls with performance metrics"""
        self.logger.info(
            "AI service called",
            request_id=request_id,
            service_name=service_name,
            duration_seconds=round(duration, 3),
            success=success,
            response_summary=self._summarize_response(response_data) if response_data else None
        )
    
    def log_security_event(self, event_type: str, request: Request, 
                          client_context: Dict[str, Any], details: Dict[str, Any]):
        """Log security-related events"""
        self.logger.warning(
            "Security event",
            event_type=event_type,
            client_ip=request.client.host,
            client_id=client_context.get("client_id"),
            path=request.url.path,
            user_agent=request.headers.get("user-agent"),
            details=details,
            timestamp=datetime.utcnow().isoformat()
        )
    
    def log_rate_limit_exceeded(self, client_context: Dict[str, Any], 
                               rule_name: str, current_usage: int, limit: int):
        """Log rate limit violations"""
        self.logger.warning(
            "Rate limit exceeded",
            client_id=client_context.get("client_id"),
            client_tier=client_context.get("tier"),
            rule_name=rule_name,
            current_usage=current_usage,
            limit=limit,
            timestamp=datetime.utcnow().isoformat()
        )
    
    def log_error(self, request_id: str, error: Exception, 
                  client_context: Dict[str, Any], additional_context: Dict[str, Any] = None):
        """Log errors with full context"""
        error_data = {
            "request_id": request_id,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "client_id": client_context.get("client_id"),
            "client_tier": client_context.get("tier"),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if additional_context:
            error_data.update(additional_context)
        
        self.logger.error("Request error", exc_info=error, **error_data)
    
    def _summarize_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create summary of response data for logging"""
        summary = {}
        
        if "processing_time" in response_data:
            summary["processing_time"] = response_data["processing_time"]
        
        if "results" in response_data:
            results = response_data["results"]
            if isinstance(results, list):
                summary["result_count"] = len(results)
            elif isinstance(results, dict):
                summary["result_keys"] = list(results.keys())
        
        if "metadata" in response_data:
            metadata = response_data["metadata"]
            if isinstance(metadata, dict):
                summary["metadata_keys"] = list(metadata.keys())
        
        return summary


class LoggingMiddleware:
    """
    Middleware for comprehensive request/response logging
    Integrates with elite client authentication for contextual logging
    """
    
    def __init__(self):
        self.structured_logger = StructuredLogger()
    
    async def __call__(self, request: Request, call_next):
        """Process request with comprehensive logging"""
        # Extract client context (this would come from auth middleware)
        client_context = getattr(request.state, "client_context", {
            "client_id": "unknown",
            "tier": "unknown",
            "processing_priority": "normal"
        })
        
        # Start request logging
        request_id = self.structured_logger.log_request_start(request, client_context)
        request.state.request_id = request_id
        
        try:
            # Process request
            response = await call_next(request)
            
            # Log successful completion
            self.structured_logger.log_request_end(
                request_id, response, client_context
            )
            
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            
            return response
            
        except Exception as error:
            # Log error
            self.structured_logger.log_error(
                request_id, error, client_context,
                {"path": request.url.path, "method": request.method}
            )
            
            # Create error response
            error_response = Response(
                content=json.dumps({
                    "error": "Internal server error",
                    "request_id": request_id
                }),
                status_code=500,
                media_type="application/json"
            )
            error_response.headers["X-Request-ID"] = request_id
            
            return error_response


# Global logger instances
elite_logger = StructuredLogger()
logging_middleware = LoggingMiddleware()