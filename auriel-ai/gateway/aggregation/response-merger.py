"""
Response Merger for AurielAI Gateway

Merges responses from multiple AI services into unified results.
Handles data transformation, conflict resolution, and response optimization.
"""

from typing import Dict, List, Any, Optional, Union
import asyncio
import json
from datetime import datetime
import numpy as np
from dataclasses import dataclass


@dataclass
class ServiceResponse:
    """Represents response from an AI service"""
    service_name: str
    status_code: int
    data: Dict[str, Any]
    processing_time: float
    confidence: Optional[float] = None
    error: Optional[str] = None


class MergeStrategy:
    """Merge strategy enumeration"""
    CONCATENATE = "concatenate"
    WEIGHTED_AVERAGE = "weighted_average"
    HIGHEST_CONFIDENCE = "highest_confidence"
    CONSENSUS = "consensus"
    PRIORITY_BASED = "priority_based"
    CUSTOM = "custom"


class ResponseMerger:
    """
    Merges responses from multiple AI services using various strategies
    Handles complex data structures and provides conflict resolution
    """
    
    def __init__(self):
        self.service_priorities = self._load_service_priorities()
        self.merge_strategies = self._load_merge_strategies()
        self.confidence_weights = self._load_confidence_weights()
    
    def _load_service_priorities(self) -> Dict[str, int]:
        """Load service priority rankings"""
        return {
            # Analysis services
            "scene-detector": 10,
            "object-tracking": 9,
            "face-emotion": 8,
            "motion-analysis": 7,
            
            # Generation services
            "thumbnail-generator": 10,
            "caption-generator": 9,
            "description-generator": 8,
            "hook-creator": 7,
            
            # Optimization services
            "color-correction": 10,
            "audio-enhancement": 9,
            "pacing-optimizer": 8,
            
            # Learning services
            "performance-predictor": 10,
            "trend-analyzer": 9,
            "click-through-predictor": 8
        }
    
    def _load_merge_strategies(self) -> Dict[str, str]:
        """Load merge strategies for different data types"""
        return {
            "detections": MergeStrategy.CONSENSUS,
            "scores": MergeStrategy.WEIGHTED_AVERAGE,
            "classifications": MergeStrategy.HIGHEST_CONFIDENCE,
            "metadata": MergeStrategy.CONCATENATE,
            "predictions": MergeStrategy.WEIGHTED_AVERAGE,
            "recommendations": MergeStrategy.PRIORITY_BASED
        }
    
    def _load_confidence_weights(self) -> Dict[str, float]:
        """Load confidence weights for services"""
        return {
            "scene-detector": 0.9,
            "object-tracking": 0.85,
            "face-emotion": 0.8,
            "thumbnail-generator": 0.95,
            "performance-predictor": 0.88
        }
    
    async def merge_responses(
        self, 
        responses: List[ServiceResponse], 
        merge_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Merge multiple service responses into unified result
        Applies appropriate merge strategies based on data types
        """
        if not responses:
            return {"error": "No responses to merge"}
        
        # Filter successful responses
        successful_responses = [r for r in responses if r.status_code == 200 and r.data]
        
        if not successful_responses:
            return {"error": "No successful responses to merge", "failures": len(responses)}
        
        # Initialize merged result
        merged_result = {
            "status": "success",
            "timestamp": datetime.utcnow().isoformat(),
            "services_used": [r.service_name for r in successful_responses],
            "total_processing_time": sum(r.processing_time for r in successful_responses),
            "data": {}
        }
        
        # Group responses by data type
        data_groups = self._group_responses_by_type(successful_responses)
        
        # Merge each data group using appropriate strategy
        for data_type, group_responses in data_groups.items():
            strategy = merge_config.get(data_type) if merge_config else self.merge_strategies.get(data_type, MergeStrategy.CONCATENATE)
            merged_result["data"][data_type] = await self._apply_merge_strategy(group_responses, strategy, data_type)
        
        # Add metadata about the merge process
        merged_result["merge_metadata"] = {
            "strategies_used": {dt: self.merge_strategies.get(dt, "default") for dt in data_groups.keys()},
            "response_count": len(successful_responses),
            "failed_services": [r.service_name for r in responses if r.status_code != 200],
            "confidence_scores": {r.service_name: r.confidence for r in successful_responses if r.confidence}
        }
        
        return merged_result
    
    def _group_responses_by_type(self, responses: List[ServiceResponse]) -> Dict[str, List[ServiceResponse]]:
        """Group responses by their data types"""
        groups = {}
        
        for response in responses:
            for key, value in response.data.items():
                if key not in groups:
                    groups[key] = []
                
                # Create a new response object for this specific data type
                type_response = ServiceResponse(
                    service_name=response.service_name,
                    status_code=response.status_code,
                    data={key: value},
                    processing_time=response.processing_time,
                    confidence=response.confidence
                )
                groups[key].append(type_response)
        
        return groups
    
    async def _apply_merge_strategy(
        self, 
        responses: List[ServiceResponse], 
        strategy: str, 
        data_type: str
    ) -> Any:
        """Apply specific merge strategy to grouped responses"""
        
        if strategy == MergeStrategy.CONCATENATE:
            return await self._merge_concatenate(responses, data_type)
        elif strategy == MergeStrategy.WEIGHTED_AVERAGE:
            return await self._merge_weighted_average(responses, data_type)
        elif strategy == MergeStrategy.HIGHEST_CONFIDENCE:
            return await self._merge_highest_confidence(responses, data_type)
        elif strategy == MergeStrategy.CONSENSUS:
            return await self._merge_consensus(responses, data_type)
        elif strategy == MergeStrategy.PRIORITY_BASED:
            return await self._merge_priority_based(responses, data_type)
        else:
            # Default to concatenation
            return await self._merge_concatenate(responses, data_type)
    
    async def _merge_concatenate(self, responses: List[ServiceResponse], data_type: str) -> Any:
        """Merge by concatenating all results"""
        results = []
        
        for response in responses:
            data = response.data.get(data_type, [])
            if isinstance(data, list):
                results.extend(data)
            elif isinstance(data, dict):
                results.append(data)
            else:
                results.append(data)
        
        return results
    
    async def _merge_weighted_average(self, responses: List[ServiceResponse], data_type: str) -> Any:
        """Merge using weighted average based on service confidence"""
        if not responses:
            return None
        
        # Extract numeric values and weights
        values = []
        weights = []
        
        for response in responses:
            data = response.data.get(data_type)
            if isinstance(data, (int, float)):
                values.append(data)
                weight = self.confidence_weights.get(response.service_name, 1.0)
                if response.confidence:
                    weight *= response.confidence
                weights.append(weight)
            elif isinstance(data, dict) and "score" in data:
                values.append(data["score"])
                weight = self.confidence_weights.get(response.service_name, 1.0)
                weights.append(weight)
        
        if not values:
            return await self._merge_concatenate(responses, data_type)
        
        # Calculate weighted average
        weighted_sum = sum(v * w for v, w in zip(values, weights))
        total_weight = sum(weights)
        
        return {
            "weighted_average": weighted_sum / total_weight if total_weight > 0 else 0,
            "individual_values": values,
            "weights_used": weights,
            "confidence": min(1.0, total_weight / len(values))
        }
    
    async def _merge_highest_confidence(self, responses: List[ServiceResponse], data_type: str) -> Any:
        """Select result with highest confidence"""
        if not responses:
            return None
        
        best_response = max(
            responses,
            key=lambda r: (r.confidence or 0.5) * self.confidence_weights.get(r.service_name, 1.0)
        )
        
        result = best_response.data.get(data_type)
        
        return {
            "selected_result": result,
            "selected_from": best_response.service_name,
            "confidence": best_response.confidence,
            "alternatives": [
                {
                    "service": r.service_name,
                    "result": r.data.get(data_type),
                    "confidence": r.confidence
                }
                for r in responses if r != best_response
            ]
        }
    
    async def _merge_consensus(self, responses: List[ServiceResponse], data_type: str) -> Any:
        """Merge based on consensus among services"""
        all_results = []
        
        for response in responses:
            data = response.data.get(data_type, [])
            if isinstance(data, list):
                all_results.extend(data)
            else:
                all_results.append(data)
        
        # Find consensus items (appearing in multiple services)
        result_counts = {}
        for result in all_results:
            result_key = json.dumps(result, sort_keys=True) if isinstance(result, dict) else str(result)
            result_counts[result_key] = result_counts.get(result_key, 0) + 1
        
        # Select items with consensus (appearing in at least 2 services or 50% threshold)
        consensus_threshold = max(2, len(responses) * 0.5)
        consensus_items = [
            json.loads(key) if key.startswith('{') else key
            for key, count in result_counts.items()
            if count >= consensus_threshold
        ]
        
        return {
            "consensus_results": consensus_items,
            "consensus_threshold": consensus_threshold,
            "all_results": all_results,
            "agreement_level": len(consensus_items) / len(all_results) if all_results else 0
        }
    
    async def _merge_priority_based(self, responses: List[ServiceResponse], data_type: str) -> Any:
        """Merge based on service priorities"""
        # Sort responses by priority
        sorted_responses = sorted(
            responses,
            key=lambda r: self.service_priorities.get(r.service_name, 0),
            reverse=True
        )
        
        # Take the result from highest priority service
        primary_result = sorted_responses[0].data.get(data_type)
        
        # Include secondary results for reference
        secondary_results = [
            {
                "service": r.service_name,
                "priority": self.service_priorities.get(r.service_name, 0),
                "result": r.data.get(data_type)
            }
            for r in sorted_responses[1:]
        ]
        
        return {
            "primary_result": primary_result,
            "primary_service": sorted_responses[0].service_name,
            "secondary_results": secondary_results
        }
    
    async def merge_video_analysis(self, responses: List[ServiceResponse]) -> Dict[str, Any]:
        """Specialized merge for video analysis responses"""
        analysis_config = {
            "scenes": MergeStrategy.CONSENSUS,
            "objects": MergeStrategy.CONSENSUS,
            "faces": MergeStrategy.CONCATENATE,
            "emotions": MergeStrategy.WEIGHTED_AVERAGE,
            "motion": MergeStrategy.HIGHEST_CONFIDENCE,
            "quality_score": MergeStrategy.WEIGHTED_AVERAGE
        }
        
        return await self.merge_responses(responses, analysis_config)
    
    async def merge_content_generation(self, responses: List[ServiceResponse]) -> Dict[str, Any]:
        """Specialized merge for content generation responses"""
        generation_config = {
            "thumbnails": MergeStrategy.PRIORITY_BASED,
            "captions": MergeStrategy.HIGHEST_CONFIDENCE,
            "descriptions": MergeStrategy.CONCATENATE,
            "hooks": MergeStrategy.CONCATENATE,
            "metadata": MergeStrategy.CONCATENATE
        }
        
        return await self.merge_responses(responses, generation_config)
    
    async def merge_predictions(self, responses: List[ServiceResponse]) -> Dict[str, Any]:
        """Specialized merge for prediction responses"""
        prediction_config = {
            "performance_score": MergeStrategy.WEIGHTED_AVERAGE,
            "ctr_prediction": MergeStrategy.WEIGHTED_AVERAGE,
            "engagement_score": MergeStrategy.WEIGHTED_AVERAGE,
            "recommendations": MergeStrategy.CONSENSUS,
            "risk_factors": MergeStrategy.CONCATENATE
        }
        
        return await self.merge_responses(responses, prediction_config)


# Global response merger instance
response_merger = ResponseMerger()