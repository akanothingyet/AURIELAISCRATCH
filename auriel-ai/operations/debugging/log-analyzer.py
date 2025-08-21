"""
Log Analyzer for AurielAI Operations

Advanced log analysis and pattern detection for system troubleshooting.
Provides intelligent parsing, anomaly detection, and root cause analysis.
"""

import re
import json
import asyncio
from typing import Dict, List, Any, Optional, Tuple, Pattern
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
from collections import defaultdict, Counter
import logging
import asyncpg
import aioredis
import elasticsearch
from elasticsearch import AsyncElasticsearch


class LogLevel(Enum):
    TRACE = "TRACE"
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    FATAL = "FATAL"


class AlertSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class LogEntry:
    """Structured log entry"""
    timestamp: datetime
    service: str
    level: LogLevel
    message: str
    request_id: Optional[str]
    user_id: Optional[str]
    client_id: Optional[str]
    trace_id: Optional[str]
    metadata: Dict[str, Any]
    raw_log: str


@dataclass
class LogPattern:
    """Detected log pattern"""
    pattern_id: str
    regex: Pattern
    description: str
    severity: AlertSeverity
    occurrence_count: int
    first_seen: datetime
    last_seen: datetime
    affected_services: List[str]
    sample_logs: List[LogEntry]


@dataclass
class AnomalyDetection:
    """Detected anomaly in log patterns"""
    anomaly_type: str
    confidence: float
    description: str
    timeline: List[Tuple[datetime, int]]
    affected_services: List[str]
    potential_causes: List[str]
    recommended_actions: List[str]


class LogAnalyzer:
    """
    Advanced log analyzer with pattern detection and anomaly identification
    """
    
    def __init__(self):
        self.elasticsearch = None
        self.redis_client = None
        self.db_pool = None
        self.logger = logging.getLogger(__name__)
        
        # Predefined error patterns
        self.error_patterns = self._load_error_patterns()
        self.service_patterns = self._load_service_patterns()
        
        # Pattern tracking
        self.detected_patterns: Dict[str, LogPattern] = {}
        self.pattern_history = defaultdict(list)
        
    async def initialize(self):
        """Initialize log analyzer"""
        self.elasticsearch = AsyncElasticsearch([
            {"host": "elasticsearch", "port": 9200}
        ])
        self.redis_client = await aioredis.from_url("redis://localhost:6379")
        self.db_pool = await asyncpg.create_pool(
            "postgresql://user:password@localhost/aurielai"
        )
        
        await self._load_existing_patterns()
        
    def _load_error_patterns(self) -> Dict[str, Pattern]:
        """Load predefined error patterns"""
        patterns = {
            "connection_timeout": re.compile(
                r"(?i).*(connection|connect).*timeout.*",
                re.IGNORECASE
            ),
            "out_of_memory": re.compile(
                r"(?i).*(out of memory|oom|memory.*exceeded).*",
                re.IGNORECASE
            ),
            "authentication_failure": re.compile(
                r"(?i).*(auth.*fail|unauthorized|invalid.*token|permission.*denied).*",
                re.IGNORECASE
            ),
            "database_error": re.compile(
                r"(?i).*(database.*error|sql.*error|connection.*refused|deadlock).*",
                re.IGNORECASE
            ),
            "rate_limit_exceeded": re.compile(
                r"(?i).*(rate.*limit|too many requests|quota.*exceeded).*",
                re.IGNORECASE
            ),
            "service_unavailable": re.compile(
                r"(?i).*(service.*unavailable|502|503|504|connection.*refused).*",
                re.IGNORECASE
            ),
            "processing_timeout": re.compile(
                r"(?i).*(processing.*timeout|task.*timeout|operation.*timeout).*",
                re.IGNORECASE
            ),
            "validation_error": re.compile(
                r"(?i).*(validation.*error|invalid.*input|bad.*request|400).*",
                re.IGNORECASE
            ),
            "file_not_found": re.compile(
                r"(?i).*(file.*not.*found|no such file|404).*",
                re.IGNORECASE
            ),
            "permission_denied": re.compile(
                r"(?i).*(permission.*denied|access.*denied|forbidden|403).*",
                re.IGNORECASE
            )
        }
        
        return patterns
    
    def _load_service_patterns(self) -> Dict[str, Dict[str, Pattern]]:
        """Load service-specific patterns"""
        return {
            "scene-detector": {
                "model_load_failure": re.compile(
                    r"(?i).*failed.*load.*model.*",
                    re.IGNORECASE
                ),
                "inference_error": re.compile(
                    r"(?i).*inference.*error.*",
                    re.IGNORECASE
                ),
                "gpu_memory_error": re.compile(
                    r"(?i).*cuda.*memory.*",
                    re.IGNORECASE
                )
            },
            "thumbnail-generator": {
                "image_processing_error": re.compile(
                    r"(?i).*image.*processing.*error.*",
                    re.IGNORECASE
                ),
                "ffmpeg_error": re.compile(
                    r"(?i).*ffmpeg.*error.*",
                    re.IGNORECASE
                )
            },
            "api-gateway": {
                "upstream_timeout": re.compile(
                    r"(?i).*upstream.*timeout.*",
                    re.IGNORECASE
                ),
                "circuit_breaker_open": re.compile(
                    r"(?i).*circuit.*breaker.*open.*",
                    re.IGNORECASE
                )
            }
        }
    
    async def _load_existing_patterns(self):
        """Load existing patterns from storage"""
        try:
            # Load patterns from Redis cache
            pattern_keys = await self.redis_client.keys("pattern:*")
            
            for key in pattern_keys:
                pattern_data = await self.redis_client.get(key)
                if pattern_data:
                    data = json.loads(pattern_data)
                    pattern_id = key.decode().split(":")[-1]
                    
                    # Reconstruct pattern object
                    self.detected_patterns[pattern_id] = LogPattern(
                        pattern_id=pattern_id,
                        regex=re.compile(data["regex"]),
                        description=data["description"],
                        severity=AlertSeverity(data["severity"]),
                        occurrence_count=data["occurrence_count"],
                        first_seen=datetime.fromisoformat(data["first_seen"]),
                        last_seen=datetime.fromisoformat(data["last_seen"]),
                        affected_services=data["affected_services"],
                        sample_logs=[]  # Don't store full logs in cache
                    )
                    
        except Exception as e:
            self.logger.error(f"Failed to load existing patterns: {str(e)}")
    
    async def analyze_logs(
        self, 
        time_window_minutes: int = 60,
        services: Optional[List[str]] = None,
        log_levels: Optional[List[LogLevel]] = None
    ) -> Dict[str, Any]:
        """Analyze logs within specified time window"""
        
        analysis_start = datetime.utcnow()
        end_time = analysis_start
        start_time = end_time - timedelta(minutes=time_window_minutes)
        
        # Query logs from Elasticsearch
        logs = await self._query_logs(start_time, end_time, services, log_levels)
        
        # Analyze logs
        analysis_result = {
            "analysis_period": {
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "duration_minutes": time_window_minutes
            },
            "total_logs": len(logs),
            "log_level_distribution": self._analyze_log_levels(logs),
            "service_distribution": self._analyze_service_distribution(logs),
            "error_patterns": await self._detect_error_patterns(logs),
            "anomalies": await self._detect_anomalies(logs),
            "trending_issues": await self._identify_trending_issues(logs),
            "root_cause_analysis": await self._perform_root_cause_analysis(logs),
            "recommendations": self._generate_recommendations(logs)
        }
        
        # Update pattern tracking
        await self._update_pattern_tracking(analysis_result["error_patterns"])
        
        return analysis_result
    
    async def _query_logs(
        self, 
        start_time: datetime, 
        end_time: datetime,
        services: Optional[List[str]] = None,
        log_levels: Optional[List[LogLevel]] = None
    ) -> List[LogEntry]:
        """Query logs from Elasticsearch"""
        
        query = {
            "query": {
                "bool": {
                    "must": [
                        {
                            "range": {
                                "timestamp": {
                                    "gte": start_time.isoformat(),
                                    "lte": end_time.isoformat()
                                }
                            }
                        }
                    ]
                }
            },
            "size": 10000,
            "sort": [{"timestamp": {"order": "desc"}}]
        }
        
        # Add service filter
        if services:
            query["query"]["bool"]["must"].append({
                "terms": {"service": services}
            })
        
        # Add log level filter
        if log_levels:
            levels = [level.value for level in log_levels]
            query["query"]["bool"]["must"].append({
                "terms": {"level": levels}
            })
        
        try:
            response = await self.elasticsearch.search(
                index="aurielai-logs-*",
                body=query
            )
            
            logs = []
            for hit in response["hits"]["hits"]:
                source = hit["_source"]
                
                log_entry = LogEntry(
                    timestamp=datetime.fromisoformat(source["timestamp"]),
                    service=source.get("service", "unknown"),
                    level=LogLevel(source.get("level", "INFO")),
                    message=source.get("message", ""),
                    request_id=source.get("request_id"),
                    user_id=source.get("user_id"),
                    client_id=source.get("client_id"),
                    trace_id=source.get("trace_id"),
                    metadata=source.get("metadata", {}),
                    raw_log=source.get("raw_log", "")
                )
                
                logs.append(log_entry)
            
            return logs
            
        except Exception as e:
            self.logger.error(f"Failed to query logs: {str(e)}")
            return []
    
    def _analyze_log_levels(self, logs: List[LogEntry]) -> Dict[str, int]:
        """Analyze distribution of log levels"""
        level_counts = Counter([log.level.value for log in logs])
        return dict(level_counts)
    
    def _analyze_service_distribution(self, logs: List[LogEntry]) -> Dict[str, int]:
        """Analyze distribution of logs by service"""
        service_counts = Counter([log.service for log in logs])
        return dict(service_counts)
    
    async def _detect_error_patterns(self, logs: List[LogEntry]) -> Dict[str, Any]:
        """Detect error patterns in logs"""
        pattern_matches = defaultdict(list)
        
        # Check against predefined patterns
        for log in logs:
            if log.level in [LogLevel.ERROR, LogLevel.FATAL, LogLevel.WARN]:
                # Check general error patterns
                for pattern_name, pattern_regex in self.error_patterns.items():
                    if pattern_regex.search(log.message):
                        pattern_matches[pattern_name].append(log)
                
                # Check service-specific patterns
                if log.service in self.service_patterns:
                    for pattern_name, pattern_regex in self.service_patterns[log.service].items():
                        if pattern_regex.search(log.message):
                            full_pattern_name = f"{log.service}_{pattern_name}"
                            pattern_matches[full_pattern_name].append(log)
        
        # Analyze pattern frequency and severity
        pattern_analysis = {}
        for pattern_name, matching_logs in pattern_matches.items():
            pattern_analysis[pattern_name] = {
                "count": len(matching_logs),
                "frequency_per_hour": len(matching_logs) / (len(logs) / 3600) if logs else 0,
                "affected_services": list(set(log.service for log in matching_logs)),
                "first_occurrence": min(log.timestamp for log in matching_logs).isoformat(),
                "last_occurrence": max(log.timestamp for log in matching_logs).isoformat(),
                "sample_messages": [log.message for log in matching_logs[:3]]
            }
        
        return pattern_analysis
    
    async def _detect_anomalies(self, logs: List[LogEntry]) -> List[AnomalyDetection]:
        """Detect anomalies in log patterns"""
        anomalies = []
        
        # Detect error rate spikes
        error_spike = self._detect_error_rate_spike(logs)
        if error_spike:
            anomalies.append(error_spike)
        
        # Detect unusual service activity
        service_anomaly = self._detect_service_anomaly(logs)
        if service_anomaly:
            anomalies.append(service_anomaly)
        
        # Detect new error patterns
        new_patterns = await self._detect_new_error_patterns(logs)
        anomalies.extend(new_patterns)
        
        return anomalies
    
    def _detect_error_rate_spike(self, logs: List[LogEntry]) -> Optional[AnomalyDetection]:
        """Detect spikes in error rates"""
        if not logs:
            return None
        
        # Group logs by 5-minute buckets
        time_buckets = defaultdict(lambda: {"total": 0, "errors": 0})
        
        for log in logs:
            bucket_time = log.timestamp.replace(minute=log.timestamp.minute // 5 * 5, second=0, microsecond=0)
            time_buckets[bucket_time]["total"] += 1
            
            if log.level in [LogLevel.ERROR, LogLevel.FATAL]:
                time_buckets[bucket_time]["errors"] += 1
        
        # Calculate error rates
        error_rates = []
        timeline = []
        
        for bucket_time, counts in sorted(time_buckets.items()):
            error_rate = counts["errors"] / counts["total"] if counts["total"] > 0 else 0
            error_rates.append(error_rate)
            timeline.append((bucket_time, counts["errors"]))
        
        # Detect spikes (simple threshold-based detection)
        if error_rates:
            avg_error_rate = sum(error_rates) / len(error_rates)
            max_error_rate = max(error_rates)
            
            if max_error_rate > avg_error_rate * 3 and max_error_rate > 0.1:  # 3x increase and >10%
                return AnomalyDetection(
                    anomaly_type="error_rate_spike",
                    confidence=0.8,
                    description=f"Error rate spiked to {max_error_rate:.1%} (avg: {avg_error_rate:.1%})",
                    timeline=timeline,
                    affected_services=list(set(log.service for log in logs if log.level in [LogLevel.ERROR, LogLevel.FATAL])),
                    potential_causes=["Service overload", "Dependency failure", "Configuration change"],
                    recommended_actions=["Check service health", "Review recent deployments", "Scale resources"]
                )
        
        return None
    
    def _detect_service_anomaly(self, logs: List[LogEntry]) -> Optional[AnomalyDetection]:
        """Detect unusual service activity patterns"""
        service_counts = self._analyze_service_distribution(logs)
        
        if len(service_counts) < 2:
            return None
        
        # Simple anomaly detection based on service log volume
        total_logs = sum(service_counts.values())
        expected_per_service = total_logs / len(service_counts)
        
        anomalous_services = []
        for service, count in service_counts.items():
            if count > expected_per_service * 3:  # 3x more than expected
                anomalous_services.append(service)
        
        if anomalous_services:
            return AnomalyDetection(
                anomaly_type="unusual_service_activity",
                confidence=0.6,
                description=f"Unusually high log volume from services: {', '.join(anomalous_services)}",
                timeline=[],
                affected_services=anomalous_services,
                potential_causes=["Service malfunction", "Increased load", "Debug logging enabled"],
                recommended_actions=["Check service health", "Review log configuration", "Monitor resource usage"]
            )
        
        return None
    
    async def _detect_new_error_patterns(self, logs: List[LogEntry]) -> List[AnomalyDetection]:
        """Detect new error patterns not seen before"""
        anomalies = []
        
        # Extract error messages
        error_logs = [log for log in logs if log.level in [LogLevel.ERROR, LogLevel.FATAL]]
        
        # Simple clustering based on message similarity
        # This is a placeholder - in production you'd use more sophisticated NLP techniques
        error_messages = [log.message for log in error_logs]
        message_counts = Counter(error_messages)
        
        # Look for new frequent errors (appearing more than 5 times)
        for message, count in message_counts.items():
            if count >= 5:
                # Check if this is a new pattern (not in our known patterns)
                is_new = True
                for pattern_regex in self.error_patterns.values():
                    if pattern_regex.search(message):
                        is_new = False
                        break
                
                if is_new:
                    anomalies.append(AnomalyDetection(
                        anomaly_type="new_error_pattern",
                        confidence=0.7,
                        description=f"New frequent error pattern detected: {message[:100]}...",
                        timeline=[],
                        affected_services=list(set(log.service for log in error_logs if log.message == message)),
                        potential_causes=["New bug introduced", "Configuration issue", "Data quality problem"],
                        recommended_actions=["Investigate error cause", "Check recent changes", "Add monitoring"]
                    ))
        
        return anomalies
    
    async def _identify_trending_issues(self, logs: List[LogEntry]) -> Dict[str, Any]:
        """Identify trending issues over time"""
        # Placeholder implementation
        return {
            "increasing_errors": [],
            "new_services_with_issues": [],
            "escalating_warnings": []
        }
    
    async def _perform_root_cause_analysis(self, logs: List[LogEntry]) -> Dict[str, Any]:
        """Perform basic root cause analysis"""
        # Placeholder implementation
        return {
            "potential_root_causes": [],
            "correlation_analysis": {},
            "dependency_issues": []
        }
    
    def _generate_recommendations(self, logs: List[LogEntry]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        error_count = len([log for log in logs if log.level in [LogLevel.ERROR, LogLevel.FATAL]])
        total_count = len(logs)
        
        if total_count > 0:
            error_rate = error_count / total_count
            
            if error_rate > 0.1:  # >10% errors
                recommendations.append("High error rate detected - investigate immediately")
            elif error_rate > 0.05:  # >5% errors
                recommendations.append("Elevated error rate - monitor closely")
        
        # Service-specific recommendations
        service_errors = defaultdict(int)
        for log in logs:
            if log.level in [LogLevel.ERROR, LogLevel.FATAL]:
                service_errors[log.service] += 1
        
        for service, error_count in service_errors.items():
            if error_count > 10:
                recommendations.append(f"Service {service} has {error_count} errors - requires attention")
        
        return recommendations
    
    async def _update_pattern_tracking(self, detected_patterns: Dict[str, Any]):
        """Update pattern tracking and storage"""
        for pattern_name, pattern_data in detected_patterns.items():
            # Update Redis cache
            cache_data = {
                "regex": pattern_name,  # Simplified for storage
                "description": f"Auto-detected pattern: {pattern_name}",
                "severity": "medium",
                "occurrence_count": pattern_data["count"],
                "first_seen": pattern_data["first_occurrence"],
                "last_seen": pattern_data["last_occurrence"],
                "affected_services": pattern_data["affected_services"]
            }
            
            await self.redis_client.set(
                f"pattern:{pattern_name}",
                json.dumps(cache_data),
                ex=86400 * 7  # 7 days expiry
            )
    
    async def get_log_summary(
        self, 
        time_window_hours: int = 24
    ) -> Dict[str, Any]:
        """Get high-level log summary"""
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=time_window_hours)
        
        # Query aggregated data
        summary_query = {
            "query": {
                "range": {
                    "timestamp": {
                        "gte": start_time.isoformat(),
                        "lte": end_time.isoformat()
                    }
                }
            },
            "aggs": {
                "services": {
                    "terms": {"field": "service"}
                },
                "levels": {
                    "terms": {"field": "level"}
                },
                "hourly_counts": {
                    "date_histogram": {
                        "field": "timestamp",
                        "interval": "1h"
                    }
                }
            },
            "size": 0
        }
        
        try:
            response = await self.elasticsearch.search(
                index="aurielai-logs-*",
                body=summary_query
            )
            
            return {
                "time_window_hours": time_window_hours,
                "total_logs": response["hits"]["total"]["value"],
                "services": {
                    bucket["key"]: bucket["doc_count"]
                    for bucket in response["aggregations"]["services"]["buckets"]
                },
                "log_levels": {
                    bucket["key"]: bucket["doc_count"]
                    for bucket in response["aggregations"]["levels"]["buckets"]
                },
                "hourly_distribution": [
                    {
                        "hour": bucket["key_as_string"],
                        "count": bucket["doc_count"]
                    }
                    for bucket in response["aggregations"]["hourly_counts"]["buckets"]
                ]
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get log summary: {str(e)}")
            return {"error": str(e)}


# Global log analyzer instance
log_analyzer = LogAnalyzer()