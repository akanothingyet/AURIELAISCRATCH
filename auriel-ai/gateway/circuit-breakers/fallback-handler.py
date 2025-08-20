"""
Fallback Handler for AurielAI Gateway

Provides intelligent fallback mechanisms when AI services are unavailable.
Implements degraded mode operations and cached responses.
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from abc import ABC, abstractmethod
import logging
from datetime import datetime, timedelta


@dataclass
class FallbackResponse:
    """Standardized fallback response structure"""
    data: Any
    source: str  # 'cache', 'static', 'alternative_service', 'degraded'
    confidence: float
    timestamp: datetime
    expires_at: Optional[datetime] = None
    metadata: Dict[str, Any] = None


class FallbackStrategy(ABC):
    """Base class for fallback strategies"""
    
    @abstractmethod
    async def execute(self, service_name: str, request_data: Dict[str, Any]) -> FallbackResponse:
        """Execute fallback strategy"""
        pass
    
    @abstractmethod
    def is_applicable(self, service_name: str, request_data: Dict[str, Any]) -> bool:
        """Check if this fallback strategy is applicable"""
        pass


class CacheFallbackStrategy(FallbackStrategy):
    """Fallback using cached responses from previous successful calls"""
    
    def __init__(self, max_age_seconds: int = 3600):
        self.cache: Dict[str, FallbackResponse] = {}
        self.max_age_seconds = max_age_seconds
        self.logger = logging.getLogger(__name__)
    
    def cache_response(self, service_name: str, request_key: str, response_data: Any):
        """Cache a successful response for future fallback use"""
        cache_key = f"{service_name}:{request_key}"
        
        fallback_response = FallbackResponse(
            data=response_data,
            source="cache",
            confidence=0.8,  # Cached responses have reduced confidence
            timestamp=datetime.utcnow(),
            expires_at=datetime.utcnow() + timedelta(seconds=self.max_age_seconds)
        )
        
        self.cache[cache_key] = fallback_response
        
        # Clean expired entries
        self._clean_expired_cache()
    
    async def execute(self, service_name: str, request_data: Dict[str, Any]) -> FallbackResponse:
        """Return cached response if available and not expired"""
        request_key = self._generate_request_key(request_data)
        cache_key = f"{service_name}:{request_key}"
        
        if cache_key in self.cache:
            cached_response = self.cache[cache_key]
            
            if cached_response.expires_at and cached_response.expires_at > datetime.utcnow():
                self.logger.info(f"Using cached fallback for {service_name}")
                return cached_response
            else:
                # Remove expired cache entry
                del self.cache[cache_key]
        
        raise FallbackNotAvailableException(f"No cached response available for {service_name}")
    
    def is_applicable(self, service_name: str, request_data: Dict[str, Any]) -> bool:
        """Check if cached response is available"""
        request_key = self._generate_request_key(request_data)
        cache_key = f"{service_name}:{request_key}"
        
        if cache_key in self.cache:
            cached_response = self.cache[cache_key]
            return cached_response.expires_at is None or cached_response.expires_at > datetime.utcnow()
        
        return False
    
    def _generate_request_key(self, request_data: Dict[str, Any]) -> str:
        """Generate cache key from request data"""
        # Simple implementation - hash relevant request parameters
        key_data = {k: v for k, v in request_data.items() if k not in ['timestamp', 'request_id']}
        return str(hash(json.dumps(key_data, sort_keys=True)))
    
    def _clean_expired_cache(self):
        """Remove expired cache entries"""
        current_time = datetime.utcnow()
        expired_keys = [
            key for key, response in self.cache.items()
            if response.expires_at and response.expires_at < current_time
        ]
        
        for key in expired_keys:
            del self.cache[key]


class StaticFallbackStrategy(FallbackStrategy):
    """Fallback using static/default responses"""
    
    def __init__(self):
        self.static_responses = self._load_static_responses()
        self.logger = logging.getLogger(__name__)
    
    def _load_static_responses(self) -> Dict[str, Dict[str, Any]]:
        """Load static fallback responses for different services"""
        return {
            "scene-detector": {
                "scenes": [{"scene_type": "unknown", "confidence": 0.3, "timestamp": 0}],
                "processing_time": 0.1,
                "fallback": True
            },
            "object-tracking": {
                "tracks": [],
                "continuity_score": 0.5,
                "processing_time": 0.1,
                "fallback": True
            },
            "face-emotion": {
                "emotions": [],
                "avg_emotion": "neutral",
                "processing_time": 0.1,
                "fallback": True
            },
            "thumbnail-generator": {
                "thumbnails": [{
                    "url": "/static/default_thumbnail.jpg",
                    "confidence": 0.3,
                    "type": "default"
                }],
                "processing_time": 0.1,
                "fallback": True
            },
            "caption-generator": {
                "captions": [{
                    "text": "[Audio content not available]",
                    "start_time": 0,
                    "end_time": 60,
                    "confidence": 0.3
                }],
                "processing_time": 0.1,
                "fallback": True
            },
            "description-generator": {
                "description": "Video content analysis temporarily unavailable. Please try again later.",
                "confidence": 0.3,
                "processing_time": 0.1,
                "fallback": True
            },
            "performance-predictor": {
                "predicted_score": 0.5,
                "confidence": 0.2,
                "factors": {"availability": "service_unavailable"},
                "processing_time": 0.1,
                "fallback": True
            }
        }
    
    async def execute(self, service_name: str, request_data: Dict[str, Any]) -> FallbackResponse:
        """Return static fallback response"""
        if service_name in self.static_responses:
            self.logger.info(f"Using static fallback for {service_name}")
            
            return FallbackResponse(
                data=self.static_responses[service_name],
                source="static",
                confidence=0.3,
                timestamp=datetime.utcnow(),
                metadata={"fallback_reason": "service_unavailable"}
            )
        
        raise FallbackNotAvailableException(f"No static fallback available for {service_name}")
    
    def is_applicable(self, service_name: str, request_data: Dict[str, Any]) -> bool:
        """Check if static fallback is available"""
        return service_name in self.static_responses


class AlternativeServiceStrategy(FallbackStrategy):
    """Fallback using alternative AI services with similar functionality"""
    
    def __init__(self):
        self.service_alternatives = self._load_service_alternatives()
        self.logger = logging.getLogger(__name__)
    
    def _load_service_alternatives(self) -> Dict[str, List[str]]:
        """Load alternative services for fallback"""
        return {
            "scene-detector": ["visual-complexity", "composition-analyzer"],
            "object-tracking": ["object-detector", "motion-analysis"],
            "face-emotion": ["face-detector"],
            "thumbnail-generator": ["frame-extractor"],
            "caption-generator": ["speech-to-text"],
            "description-generator": ["metadata-generator"],
            "performance-predictor": ["trend-analyzer", "click-through-predictor"]
        }
    
    async def execute(self, service_name: str, request_data: Dict[str, Any]) -> FallbackResponse:
        """Use alternative service as fallback"""
        alternatives = self.service_alternatives.get(service_name, [])
        
        if not alternatives:
            raise FallbackNotAvailableException(f"No alternative services for {service_name}")
        
        # Try alternatives in order
        for alternative in alternatives:
            try:
                # This would call the alternative service
                # Implementation would depend on service registry and client
                alternative_response = await self._call_alternative_service(
                    alternative, request_data
                )
                
                self.logger.info(f"Using alternative service {alternative} for {service_name}")
                
                return FallbackResponse(
                    data=alternative_response,
                    source="alternative_service",
                    confidence=0.6,
                    timestamp=datetime.utcnow(),
                    metadata={"alternative_service": alternative}
                )
                
            except Exception as e:
                self.logger.warning(f"Alternative service {alternative} failed: {str(e)}")
                continue
        
        raise FallbackNotAvailableException(f"All alternative services failed for {service_name}")
    
    def is_applicable(self, service_name: str, request_data: Dict[str, Any]) -> bool:
        """Check if alternative services are available"""
        return service_name in self.service_alternatives
    
    async def _call_alternative_service(self, service_name: str, request_data: Dict[str, Any]):
        """Call alternative service (placeholder implementation)"""
        # This would integrate with the actual service registry and HTTP client
        # For now, return a mock response
        return {
            "alternative_result": True,
            "original_service_unavailable": True,
            "processing_time": 0.5
        }


class DegradedModeStrategy(FallbackStrategy):
    """Fallback using simplified/degraded functionality"""
    
    def __init__(self):
        self.degraded_handlers = self._load_degraded_handlers()
        self.logger = logging.getLogger(__name__)
    
    def _load_degraded_handlers(self) -> Dict[str, Callable]:
        """Load degraded mode handlers for different services"""
        return {
            "scene-detector": self._degraded_scene_detection,
            "object-tracking": self._degraded_object_tracking,
            "face-emotion": self._degraded_face_analysis,
            "thumbnail-generator": self._degraded_thumbnail_generation,
            "performance-predictor": self._degraded_performance_prediction
        }
    
    async def execute(self, service_name: str, request_data: Dict[str, Any]) -> FallbackResponse:
        """Execute degraded mode functionality"""
        if service_name in self.degraded_handlers:
            self.logger.info(f"Using degraded mode for {service_name}")
            
            degraded_result = await self.degraded_handlers[service_name](request_data)
            
            return FallbackResponse(
                data=degraded_result,
                source="degraded",
                confidence=0.4,
                timestamp=datetime.utcnow(),
                metadata={"degraded_mode": True}
            )
        
        raise FallbackNotAvailableException(f"No degraded mode available for {service_name}")
    
    def is_applicable(self, service_name: str, request_data: Dict[str, Any]) -> bool:
        """Check if degraded mode is available"""
        return service_name in self.degraded_handlers
    
    async def _degraded_scene_detection(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Simplified scene detection using basic heuristics"""
        # Placeholder implementation - would use simple image analysis
        return {
            "scenes": [{
                "scene_type": "general",
                "confidence": 0.4,
                "method": "heuristic",
                "timestamp": 0
            }],
            "processing_time": 0.2,
            "degraded_mode": True
        }
    
    async def _degraded_object_tracking(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Simplified object tracking"""
        return {
            "tracks": [],
            "method": "simplified",
            "processing_time": 0.1,
            "degraded_mode": True
        }
    
    async def _degraded_face_analysis(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Basic face detection without emotion analysis"""
        return {
            "faces": [],
            "emotions": [],
            "method": "basic_detection",
            "processing_time": 0.15,
            "degraded_mode": True
        }
    
    async def _degraded_thumbnail_generation(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Simple frame extraction for thumbnails"""
        return {
            "thumbnails": [{
                "method": "frame_extraction",
                "confidence": 0.4,
                "position": "middle"
            }],
            "processing_time": 0.3,
            "degraded_mode": True
        }
    
    async def _degraded_performance_prediction(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Basic performance prediction using historical averages"""
        return {
            "predicted_score": 0.6,  # Conservative average
            "confidence": 0.3,
            "method": "historical_average",
            "processing_time": 0.05,
            "degraded_mode": True
        }


class FallbackHandler:
    """
    Main fallback handler that orchestrates different fallback strategies
    """
    
    def __init__(self):
        self.strategies: List[FallbackStrategy] = [
            CacheFallbackStrategy(),
            AlternativeServiceStrategy(),
            DegradedModeStrategy(),
            StaticFallbackStrategy()  # Last resort
        ]
        self.logger = logging.getLogger(__name__)
        self.fallback_stats = {
            "total_fallbacks": 0,
            "fallback_by_strategy": {},
            "fallback_by_service": {}
        }
    
    async def handle_fallback(
        self, 
        service_name: str, 
        request_data: Dict[str, Any]
    ) -> FallbackResponse:
        """
        Handle fallback by trying strategies in order of preference
        """
        self.fallback_stats["total_fallbacks"] += 1
        self.fallback_stats["fallback_by_service"][service_name] = (
            self.fallback_stats["fallback_by_service"].get(service_name, 0) + 1
        )
        
        for strategy in self.strategies:
            if strategy.is_applicable(service_name, request_data):
                try:
                    response = await strategy.execute(service_name, request_data)
                    
                    # Update statistics
                    strategy_name = strategy.__class__.__name__
                    self.fallback_stats["fallback_by_strategy"][strategy_name] = (
                        self.fallback_stats["fallback_by_strategy"].get(strategy_name, 0) + 1
                    )
                    
                    self.logger.info(
                        f"Fallback successful for {service_name} using {strategy_name}"
                    )
                    
                    return response
                    
                except Exception as e:
                    self.logger.warning(
                        f"Fallback strategy {strategy.__class__.__name__} failed for {service_name}: {str(e)}"
                    )
                    continue
        
        # All strategies failed
        self.logger.error(f"All fallback strategies failed for {service_name}")
        raise FallbackNotAvailableException(f"No fallback available for {service_name}")
    
    def cache_successful_response(
        self, 
        service_name: str, 
        request_data: Dict[str, Any], 
        response_data: Any
    ):
        """Cache successful response for future fallback use"""
        cache_strategy = next(
            (s for s in self.strategies if isinstance(s, CacheFallbackStrategy)), 
            None
        )
        
        if cache_strategy:
            request_key = cache_strategy._generate_request_key(request_data)
            cache_strategy.cache_response(service_name, request_key, response_data)
    
    def get_fallback_stats(self) -> Dict[str, Any]:
        """Get fallback usage statistics"""
        return {
            "total_fallbacks": self.fallback_stats["total_fallbacks"],
            "fallback_by_strategy": self.fallback_stats["fallback_by_strategy"],
            "fallback_by_service": self.fallback_stats["fallback_by_service"],
            "available_strategies": [s.__class__.__name__ for s in self.strategies]
        }


# Custom exception
class FallbackNotAvailableException(Exception):
    """Raised when no fallback mechanism is available"""
    pass


# Global fallback handler instance
fallback_handler = FallbackHandler()