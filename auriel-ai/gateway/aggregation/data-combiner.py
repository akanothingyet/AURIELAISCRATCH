"""
Data Combiner for AurielAI Gateway

Combines and transforms data from multiple AI services for unified presentation.
Handles data normalization, format conversion, and intelligent aggregation.
"""

from typing import Dict, List, Any, Optional, Tuple, Union
import asyncio
import json
from datetime import datetime, timedelta
import numpy as np
from dataclasses import dataclass, asdict
from enum import Enum
import pandas as pd


class DataType(Enum):
    """Data type enumeration for intelligent handling"""
    DETECTION = "detection"
    CLASSIFICATION = "classification"
    SCORE = "score"
    METADATA = "metadata"
    TIMELINE = "timeline"
    PREDICTION = "prediction"
    RECOMMENDATION = "recommendation"


@dataclass
class NormalizedData:
    """Standardized data structure for combined results"""
    service_name: str
    data_type: DataType
    content: Any
    confidence: float
    timestamp: datetime
    processing_time: float
    metadata: Dict[str, Any]


class DataNormalizer:
    """Normalizes data from different AI services into standardized format"""
    
    def __init__(self):
        self.normalization_rules = self._load_normalization_rules()
    
    def _load_normalization_rules(self) -> Dict[str, Dict[str, Any]]:
        """Load normalization rules for different services"""
        return {
            "scene-detector": {
                "output_format": "detections",
                "confidence_field": "confidence",
                "bbox_format": "xywh",
                "timestamp_field": "frame_time"
            },
            "object-tracking": {
                "output_format": "tracks",
                "confidence_field": "track_confidence",
                "bbox_format": "xyxy",
                "id_field": "track_id"
            },
            "face-emotion": {
                "output_format": "emotions",
                "confidence_field": "emotion_confidence",
                "bbox_format": "xywh",
                "emotion_field": "dominant_emotion"
            },
            "thumbnail-generator": {
                "output_format": "candidates",
                "confidence_field": "aesthetic_score",
                "quality_field": "quality_score"
            },
            "performance-predictor": {
                "output_format": "predictions",
                "confidence_field": "prediction_confidence",
                "score_field": "predicted_score"
            }
        }
    
    async def normalize_service_response(
        self, 
        service_name: str, 
        raw_data: Dict[str, Any]
    ) -> List[NormalizedData]:
        """Normalize response from a specific service"""
        rules = self.normalization_rules.get(service_name, {})
        normalized_items = []
        
        # Determine data type based on service and content
        data_type = self._infer_data_type(service_name, raw_data)
        
        if service_name.endswith("-detector") or service_name.endswith("-tracking"):
            normalized_items.extend(
                await self._normalize_detection_data(service_name, raw_data, rules, data_type)
            )
        elif service_name.endswith("-generator"):
            normalized_items.extend(
                await self._normalize_generation_data(service_name, raw_data, rules, data_type)
            )
        elif service_name.endswith("-predictor"):
            normalized_items.extend(
                await self._normalize_prediction_data(service_name, raw_data, rules, data_type)
            )
        else:
            # Generic normalization
            normalized_items.extend(
                await self._normalize_generic_data(service_name, raw_data, rules, data_type)
            )
        
        return normalized_items
    
    def _infer_data_type(self, service_name: str, data: Dict[str, Any]) -> DataType:
        """Infer data type based on service name and data structure"""
        if "detections" in data or "objects" in data or "faces" in data:
            return DataType.DETECTION
        elif "predictions" in data or "score" in data:
            return DataType.PREDICTION
        elif "classifications" in data or "category" in data:
            return DataType.CLASSIFICATION
        elif "timeline" in data or "frames" in data:
            return DataType.TIMELINE
        elif "recommendations" in data:
            return DataType.RECOMMENDATION
        else:
            return DataType.METADATA
    
    async def _normalize_detection_data(
        self, 
        service_name: str, 
        data: Dict[str, Any], 
        rules: Dict[str, Any],
        data_type: DataType
    ) -> List[NormalizedData]:
        """Normalize detection/tracking data"""
        normalized = []
        detections = data.get("detections", data.get("objects", data.get("faces", [])))
        
        for detection in detections:
            # Normalize bounding box format
            bbox = detection.get("bbox", detection.get("bounding_box"))
            if bbox and rules.get("bbox_format") == "xyxy":
                # Convert from xyxy to xywh if needed
                if len(bbox) == 4 and isinstance(bbox[0], (int, float)):
                    x1, y1, x2, y2 = bbox
                    bbox = [x1, y1, x2 - x1, y2 - y1]
            
            normalized_item = NormalizedData(
                service_name=service_name,
                data_type=data_type,
                content={
                    "label": detection.get("label", detection.get("class_name", "unknown")),
                    "bbox": bbox,
                    "confidence": detection.get(rules.get("confidence_field", "confidence"), 0.0),
                    "attributes": {k: v for k, v in detection.items() 
                                if k not in ["label", "bbox", "confidence", "class_name"]}
                },
                confidence=detection.get(rules.get("confidence_field", "confidence"), 0.0),
                timestamp=datetime.utcnow(),
                processing_time=data.get("processing_time", 0.0),
                metadata={"original_format": rules.get("bbox_format", "unknown")}
            )
            normalized.append(normalized_item)
        
        return normalized
    
    async def _normalize_generation_data(
        self, 
        service_name: str, 
        data: Dict[str, Any], 
        rules: Dict[str, Any],
        data_type: DataType
    ) -> List[NormalizedData]:
        """Normalize content generation data"""
        normalized = []
        
        # Handle different generation types
        if "thumbnails" in data:
            for thumb in data["thumbnails"]:
                normalized.append(NormalizedData(
                    service_name=service_name,
                    data_type=data_type,
                    content={
                        "url": thumb.get("url"),
                        "path": thumb.get("path"),
                        "quality_score": thumb.get("quality_score", 0.0),
                        "aesthetic_score": thumb.get("aesthetic_score", 0.0),
                        "dimensions": thumb.get("dimensions", {})
                    },
                    confidence=thumb.get("aesthetic_score", 0.0),
                    timestamp=datetime.utcnow(),
                    processing_time=data.get("processing_time", 0.0),
                    metadata={"generation_params": thumb.get("params", {})}
                ))
        
        elif "captions" in data:
            for caption in data["captions"]:
                normalized.append(NormalizedData(
                    service_name=service_name,
                    data_type=data_type,
                    content={
                        "text": caption.get("text"),
                        "start_time": caption.get("start_time"),
                        "end_time": caption.get("end_time"),
                        "confidence": caption.get("confidence", 0.0)
                    },
                    confidence=caption.get("confidence", 0.0),
                    timestamp=datetime.utcnow(),
                    processing_time=data.get("processing_time", 0.0),
                    metadata={"language": caption.get("language", "en")}
                ))
        
        else:
            # Generic generation data
            normalized.append(NormalizedData(
                service_name=service_name,
                data_type=data_type,
                content=data,
                confidence=data.get("confidence", 0.5),
                timestamp=datetime.utcnow(),
                processing_time=data.get("processing_time", 0.0),
                metadata={}
            ))
        
        return normalized
    
    async def _normalize_prediction_data(
        self, 
        service_name: str, 
        data: Dict[str, Any], 
        rules: Dict[str, Any],
        data_type: DataType
    ) -> List[NormalizedData]:
        """Normalize prediction data"""
        normalized = []
        
        predictions = data.get("predictions", [data] if "score" in data else [])
        
        for prediction in predictions:
            normalized.append(NormalizedData(
                service_name=service_name,
                data_type=data_type,
                content={
                    "predicted_value": prediction.get("score", prediction.get("predicted_value")),
                    "confidence_interval": prediction.get("confidence_interval"),
                    "factors": prediction.get("factors", prediction.get("feature_importance", {})),
                    "recommendations": prediction.get("recommendations", [])
                },
                confidence=prediction.get("confidence", prediction.get("prediction_confidence", 0.0)),
                timestamp=datetime.utcnow(),
                processing_time=data.get("processing_time", 0.0),
                metadata={"model_version": prediction.get("model_version")}
            ))
        
        return normalized
    
    async def _normalize_generic_data(
        self, 
        service_name: str, 
        data: Dict[str, Any], 
        rules: Dict[str, Any],
        data_type: DataType
    ) -> List[NormalizedData]:
        """Generic data normalization"""
        return [NormalizedData(
            service_name=service_name,
            data_type=data_type,
            content=data,
            confidence=data.get("confidence", 0.5),
            timestamp=datetime.utcnow(),
            processing_time=data.get("processing_time", 0.0),
            metadata={}
        )]


class DataCombiner:
    """
    Combines normalized data from multiple services into coherent results
    Handles temporal alignment, spatial correlation, and semantic grouping
    """
    
    def __init__(self):
        self.normalizer = DataNormalizer()
        self.combination_strategies = self._load_combination_strategies()
    
    def _load_combination_strategies(self) -> Dict[str, str]:
        """Load combination strategies for different data types"""
        return {
            DataType.DETECTION: "spatial_temporal",
            DataType.CLASSIFICATION: "confidence_weighted",
            DataType.SCORE: "statistical_aggregation",
            DataType.TIMELINE: "temporal_merge",
            DataType.PREDICTION: "ensemble_prediction",
            DataType.RECOMMENDATION: "ranked_merge"
        }
    
    async def combine_service_data(
        self, 
        service_responses: Dict[str, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Combine data from multiple services into unified result
        Handles normalization, correlation, and intelligent aggregation
        """
        # Normalize all service responses
        all_normalized = []
        
        for service_name, response_data in service_responses.items():
            normalized_items = await self.normalizer.normalize_service_response(
                service_name, response_data
            )
            all_normalized.extend(normalized_items)
        
        # Group by data type
        data_by_type = {}
        for item in all_normalized:
            data_type = item.data_type
            if data_type not in data_by_type:
                data_by_type[data_type] = []
            data_by_type[data_type].append(item)
        
        # Combine each data type using appropriate strategy
        combined_result = {
            "timestamp": datetime.utcnow().isoformat(),
            "services_combined": list(service_responses.keys()),
            "data_types": list(data_by_type.keys()),
            "combined_data": {}
        }
        
        for data_type, items in data_by_type.items():
            strategy = self.combination_strategies.get(data_type, "simple_merge")
            combined_result["combined_data"][data_type.value] = await self._apply_combination_strategy(
                items, strategy
            )
        
        # Add cross-service correlations
        combined_result["correlations"] = await self._find_cross_service_correlations(all_normalized)
        
        # Generate insights
        combined_result["insights"] = await self._generate_insights(all_normalized)
        
        return combined_result
    
    async def _apply_combination_strategy(
        self, 
        items: List[NormalizedData], 
        strategy: str
    ) -> Dict[str, Any]:
        """Apply specific combination strategy to grouped data"""
        
        if strategy == "spatial_temporal":
            return await self._combine_spatial_temporal(items)
        elif strategy == "confidence_weighted":
            return await self._combine_confidence_weighted(items)
        elif strategy == "statistical_aggregation":
            return await self._combine_statistical_aggregation(items)
        elif strategy == "temporal_merge":
            return await self._combine_temporal_merge(items)
        elif strategy == "ensemble_prediction":
            return await self._combine_ensemble_prediction(items)
        elif strategy == "ranked_merge":
            return await self._combine_ranked_merge(items)
        else:
            return await self._combine_simple_merge(items)
    
    async def _combine_spatial_temporal(self, items: List[NormalizedData]) -> Dict[str, Any]:
        """Combine detection data using spatial-temporal correlation"""
        # Group detections by spatial proximity and temporal overlap
        clusters = []
        
        for item in items:
            bbox = item.content.get("bbox")
            if bbox:
                # Find spatially close detections
                matched_cluster = None
                for cluster in clusters:
                    if self._is_spatially_close(bbox, cluster["representative_bbox"]):
                        cluster["items"].append(item)
                        matched_cluster = cluster
                        break
                
                if not matched_cluster:
                    clusters.append({
                        "representative_bbox": bbox,
                        "items": [item],
                        "confidence": item.confidence
                    })
        
        # Merge clusters
        combined_detections = []
        for cluster in clusters:
            combined_detections.append({
                "bbox": cluster["representative_bbox"],
                "combined_confidence": np.mean([item.confidence for item in cluster["items"]]),
                "contributing_services": [item.service_name for item in cluster["items"]],
                "labels": list(set(item.content.get("label", "unknown") for item in cluster["items"])),
                "consensus_level": len(cluster["items"])
            })
        
        return {
            "detections": combined_detections,
            "total_clusters": len(clusters),
            "strategy": "spatial_temporal"
        }
    
    async def _combine_confidence_weighted(self, items: List[NormalizedData]) -> Dict[str, Any]:
        """Combine classifications using confidence weighting"""
        # Group by classification label
        label_groups = {}
        for item in items:
            label = item.content.get("label", "unknown")
            if label not in label_groups:
                label_groups[label] = []
            label_groups[label].append(item)
        
        # Calculate weighted confidence for each label
        weighted_classifications = []
        for label, group_items in label_groups.items():
            total_weight = sum(item.confidence for item in group_items)
            weighted_confidence = total_weight / len(group_items)
            
            weighted_classifications.append({
                "label": label,
                "weighted_confidence": weighted_confidence,
                "supporting_services": [item.service_name for item in group_items],
                "vote_count": len(group_items)
            })
        
        # Sort by weighted confidence
        weighted_classifications.sort(key=lambda x: x["weighted_confidence"], reverse=True)
        
        return {
            "classifications": weighted_classifications,
            "strategy": "confidence_weighted"
        }
    
    async def _combine_statistical_aggregation(self, items: List[NormalizedData]) -> Dict[str, Any]:
        """Combine scores using statistical methods"""
        scores = [item.content.get("predicted_value", 0) for item in items]
        confidences = [item.confidence for item in items]
        
        if not scores:
            return {"error": "No scores to aggregate"}
        
        # Calculate statistics
        stats = {
            "mean": np.mean(scores),
            "median": np.median(scores),
            "std": np.std(scores),
            "min": np.min(scores),
            "max": np.max(scores),
            "weighted_mean": np.average(scores, weights=confidences) if confidences else np.mean(scores),
            "confidence_weighted_std": np.sqrt(np.average((scores - np.mean(scores))**2, weights=confidences)) if confidences else np.std(scores)
        }
        
        return {
            "aggregated_scores": stats,
            "individual_scores": [
                {"service": item.service_name, "score": score, "confidence": conf}
                for item, score, conf in zip(items, scores, confidences)
            ],
            "strategy": "statistical_aggregation"
        }
    
    async def _combine_temporal_merge(self, items: List[NormalizedData]) -> Dict[str, Any]:
        """Combine timeline data by temporal alignment"""
        # Sort by timestamp
        sorted_items = sorted(items, key=lambda x: x.timestamp)
        
        # Create timeline
        timeline = []
        for item in sorted_items:
            timeline.append({
                "timestamp": item.timestamp.isoformat(),
                "service": item.service_name,
                "content": item.content,
                "confidence": item.confidence
            })
        
        return {
            "timeline": timeline,
            "duration": (sorted_items[-1].timestamp - sorted_items[0].timestamp).total_seconds() if len(sorted_items) > 1 else 0,
            "strategy": "temporal_merge"
        }
    
    async def _combine_ensemble_prediction(self, items: List[NormalizedData]) -> Dict[str, Any]:
        """Combine predictions using ensemble methods"""
        predictions = []
        for item in items:
            pred_value = item.content.get("predicted_value")
            if pred_value is not None:
                predictions.append({
                    "service": item.service_name,
                    "value": pred_value,
                    "confidence": item.confidence
                })
        
        if not predictions:
            return {"error": "No predictions to ensemble"}
        
        # Ensemble methods
        values = [p["value"] for p in predictions]
        confidences = [p["confidence"] for p in predictions]
        
        ensemble_result = {
            "simple_average": np.mean(values),
            "weighted_average": np.average(values, weights=confidences),
            "median": np.median(values),
            "confidence_interval": [
                np.percentile(values, 25),
                np.percentile(values, 75)
            ],
            "ensemble_confidence": np.mean(confidences),
            "individual_predictions": predictions
        }
        
        return {
            "ensemble_prediction": ensemble_result,
            "strategy": "ensemble_prediction"
        }
    
    async def _combine_ranked_merge(self, items: List[NormalizedData]) -> Dict[str, Any]:
        """Combine recommendations using ranking"""
        # Sort by confidence
        sorted_items = sorted(items, key=lambda x: x.confidence, reverse=True)
        
        recommendations = []
        for i, item in enumerate(sorted_items):
            recommendations.append({
                "rank": i + 1,
                "service": item.service_name,
                "content": item.content,
                "confidence": item.confidence,
                "weight": item.confidence / sum(it.confidence for it in sorted_items)
            })
        
        return {
            "ranked_recommendations": recommendations,
            "strategy": "ranked_merge"
        }
    
    async def _combine_simple_merge(self, items: List[NormalizedData]) -> Dict[str, Any]:
        """Simple merge for generic data"""
        return {
            "items": [asdict(item) for item in items],
            "count": len(items),
            "strategy": "simple_merge"
        }
    
    def _is_spatially_close(self, bbox1: List[float], bbox2: List[float], threshold: float = 0.3) -> bool:
        """Check if two bounding boxes are spatially close"""
        if not bbox1 or not bbox2 or len(bbox1) != 4 or len(bbox2) != 4:
            return False
        
        # Calculate IoU (Intersection over Union)
        x1_1, y1_1, w1, h1 = bbox1
        x1_2, y1_2, w2, h2 = bbox2
        
        x2_1, y2_1 = x1_1 + w1, y1_1 + h1
        x2_2, y2_2 = x1_2 + w2, y1_2 + h2
        
        # Calculate intersection
        x_left = max(x1_1, x1_2)
        y_top = max(y1_1, y1_2)
        x_right = min(x2_1, x2_2)
        y_bottom = min(y2_1, y2_2)
        
        if x_right < x_left or y_bottom < y_top:
            return False
        
        intersection = (x_right - x_left) * (y_bottom - y_top)
        union = w1 * h1 + w2 * h2 - intersection
        
        iou = intersection / union if union > 0 else 0
        return iou > threshold
    
    async def _find_cross_service_correlations(
        self, 
        all_normalized: List[NormalizedData]
    ) -> Dict[str, Any]:
        """Find correlations between different services' outputs"""
        correlations = {}
        
        # Group by service
        by_service = {}
        for item in all_normalized:
            if item.service_name not in by_service:
                by_service[item.service_name] = []
            by_service[item.service_name].append(item)
        
        # Calculate correlations between services
        services = list(by_service.keys())
        for i, service1 in enumerate(services):
            for service2 in services[i+1:]:
                correlation = await self._calculate_service_correlation(
                    by_service[service1], by_service[service2]
                )
                if correlation:
                    correlations[f"{service1}_{service2}"] = correlation
        
        return correlations
    
    async def _calculate_service_correlation(
        self, 
        items1: List[NormalizedData], 
        items2: List[NormalizedData]
    ) -> Optional[Dict[str, Any]]:
        """Calculate correlation between two services' outputs"""
        # Simple correlation based on confidence scores
        confidences1 = [item.confidence for item in items1]
        confidences2 = [item.confidence for item in items2]
        
        if len(confidences1) > 1 and len(confidences2) > 1:
            # Pad to same length
            max_len = max(len(confidences1), len(confidences2))
            confidences1 += [0] * (max_len - len(confidences1))
            confidences2 += [0] * (max_len - len(confidences2))
            
            correlation = np.corrcoef(confidences1, confidences2)[0, 1]
            if not np.isnan(correlation):
                return {
                    "confidence_correlation": float(correlation),
                    "sample_size1": len(items1),
                    "sample_size2": len(items2)
                }
        
        return None
    
    async def _generate_insights(self, all_normalized: List[NormalizedData]) -> Dict[str, Any]:
        """Generate insights from combined data"""
        insights = {
            "total_services": len(set(item.service_name for item in all_normalized)),
            "total_data_points": len(all_normalized),
            "data_type_distribution": {},
            "service_performance": {},
            "confidence_distribution": {
                "high_confidence": 0,  # > 0.8
                "medium_confidence": 0,  # 0.5-0.8
                "low_confidence": 0  # < 0.5
            }
        }
        
        # Data type distribution
        for item in all_normalized:
            data_type = item.data_type.value
            insights["data_type_distribution"][data_type] = insights["data_type_distribution"].get(data_type, 0) + 1
        
        # Service performance
        for item in all_normalized:
            service = item.service_name
            if service not in insights["service_performance"]:
                insights["service_performance"][service] = {
                    "data_points": 0,
                    "avg_confidence": 0,
                    "avg_processing_time": 0
                }
            
            perf = insights["service_performance"][service]
            perf["data_points"] += 1
            perf["avg_confidence"] = (perf["avg_confidence"] * (perf["data_points"] - 1) + item.confidence) / perf["data_points"]
            perf["avg_processing_time"] = (perf["avg_processing_time"] * (perf["data_points"] - 1) + item.processing_time) / perf["data_points"]
        
        # Confidence distribution
        for item in all_normalized:
            if item.confidence > 0.8:
                insights["confidence_distribution"]["high_confidence"] += 1
            elif item.confidence > 0.5:
                insights["confidence_distribution"]["medium_confidence"] += 1
            else:
                insights["confidence_distribution"]["low_confidence"] += 1
        
        return insights


# Global data combiner instance
data_combiner = DataCombiner()