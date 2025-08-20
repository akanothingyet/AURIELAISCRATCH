"""
Manual Override Controller for AurielAI Operations

Provides emergency controls and manual intervention capabilities for system operators.
Includes service management, processing control, and quality assurance overrides.
"""

import asyncio
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import logging
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel
import aioredis
import httpx


class OverrideType(Enum):
    SERVICE_CONTROL = "service_control"
    PROCESSING_HALT = "processing_halt"
    QUALITY_OVERRIDE = "quality_override"
    CLIENT_PRIORITY = "client_priority"
    EMERGENCY_STOP = "emergency_stop"
    CONFIGURATION = "configuration"


class OverrideStatus(Enum):
    PENDING = "pending"
    ACTIVE = "active" 
    EXPIRED = "expired"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


@dataclass
class OverrideRecord:
    """Record of manual override action"""
    id: str
    type: OverrideType
    status: OverrideStatus
    operator: str
    reason: str
    target_service: Optional[str]
    target_client: Optional[str]
    parameters: Dict[str, Any]
    created_at: datetime
    expires_at: Optional[datetime]
    applied_at: Optional[datetime]
    cancelled_at: Optional[datetime]
    metadata: Dict[str, Any]


class ServiceControlRequest(BaseModel):
    """Request for service control operations"""
    service_name: str
    action: str  # start, stop, restart, configure
    parameters: Optional[Dict[str, Any]] = {}
    reason: str
    duration_minutes: Optional[int] = None


class ProcessingOverrideRequest(BaseModel):
    """Request for processing pipeline overrides"""
    client_id: Optional[str] = None
    video_id: Optional[str] = None
    override_type: str  # halt, priority, quality_boost, manual_review
    parameters: Dict[str, Any] = {}
    reason: str
    duration_minutes: Optional[int] = 60


class QualityOverrideRequest(BaseModel):
    """Request for quality control overrides"""
    content_id: str
    override_action: str  # approve, reject, flag, reprocess
    quality_threshold: Optional[float] = None
    manual_review_required: bool = False
    reason: str


class OverrideController:
    """
    Main controller for manual override operations
    Provides secure, audited manual control capabilities
    """
    
    def __init__(self):
        self.redis_client = None
        self.override_records: Dict[str, OverrideRecord] = {}
        self.active_overrides: Dict[str, List[str]] = {}  # service -> [override_ids]
        self.logger = logging.getLogger(__name__)
        self.notification_channels = []
        
    async def initialize(self):
        """Initialize override controller"""
        self.redis_client = await aioredis.from_url("redis://localhost:6379")
        await self._load_active_overrides()
        await self._start_background_tasks()
    
    async def _load_active_overrides(self):
        """Load active overrides from persistent storage"""
        try:
            keys = await self.redis_client.keys("override:*")
            for key in keys:
                data = await self.redis_client.get(key)
                if data:
                    override_data = json.loads(data)
                    override_id = key.decode().split(":")[-1]
                    
                    # Recreate override record
                    record = OverrideRecord(
                        id=override_id,
                        type=OverrideType(override_data["type"]),
                        status=OverrideStatus(override_data["status"]),
                        operator=override_data["operator"],
                        reason=override_data["reason"],
                        target_service=override_data.get("target_service"),
                        target_client=override_data.get("target_client"),
                        parameters=override_data["parameters"],
                        created_at=datetime.fromisoformat(override_data["created_at"]),
                        expires_at=datetime.fromisoformat(override_data["expires_at"]) if override_data.get("expires_at") else None,
                        applied_at=datetime.fromisoformat(override_data["applied_at"]) if override_data.get("applied_at") else None,
                        cancelled_at=datetime.fromisoformat(override_data["cancelled_at"]) if override_data.get("cancelled_at") else None,
                        metadata=override_data.get("metadata", {})
                    )
                    
                    self.override_records[override_id] = record
                    
        except Exception as e:
            self.logger.error(f"Failed to load active overrides: {str(e)}")
    
    async def create_service_override(
        self, 
        request: ServiceControlRequest, 
        operator: str
    ) -> str:
        """Create service control override"""
        override_id = f"service_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{request.service_name}"
        
        expires_at = None
        if request.duration_minutes:
            expires_at = datetime.utcnow() + timedelta(minutes=request.duration_minutes)
        
        override = OverrideRecord(
            id=override_id,
            type=OverrideType.SERVICE_CONTROL,
            status=OverrideStatus.PENDING,
            operator=operator,
            reason=request.reason,
            target_service=request.service_name,
            target_client=None,
            parameters={
                "action": request.action,
                "parameters": request.parameters
            },
            created_at=datetime.utcnow(),
            expires_at=expires_at,
            applied_at=None,
            cancelled_at=None,
            metadata={}
        )
        
        # Store override
        await self._store_override(override)
        
        # Execute service control
        success = await self._execute_service_control(request, override_id)
        
        if success:
            override.status = OverrideStatus.ACTIVE
            override.applied_at = datetime.utcnow()
            await self._store_override(override)
            
            # Track active override
            if request.service_name not in self.active_overrides:
                self.active_overrides[request.service_name] = []
            self.active_overrides[request.service_name].append(override_id)
            
            await self._notify_override_applied(override)
        
        return override_id
    
    async def create_processing_override(
        self, 
        request: ProcessingOverrideRequest, 
        operator: str
    ) -> str:
        """Create processing pipeline override"""
        override_id = f"processing_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        
        expires_at = datetime.utcnow() + timedelta(minutes=request.duration_minutes)
        
        override = OverrideRecord(
            id=override_id,
            type=OverrideType.PROCESSING_HALT if request.override_type == "halt" else OverrideType.CLIENT_PRIORITY,
            status=OverrideStatus.PENDING,
            operator=operator,
            reason=request.reason,
            target_service=None,
            target_client=request.client_id,
            parameters={
                "override_type": request.override_type,
                "video_id": request.video_id,
                "parameters": request.parameters
            },
            created_at=datetime.utcnow(),
            expires_at=expires_at,
            applied_at=None,
            cancelled_at=None,
            metadata={}
        )
        
        # Store and execute override
        await self._store_override(override)
        success = await self._execute_processing_override(request, override_id)
        
        if success:
            override.status = OverrideStatus.ACTIVE
            override.applied_at = datetime.utcnow()
            await self._store_override(override)
            await self._notify_override_applied(override)
        
        return override_id
    
    async def create_quality_override(
        self, 
        request: QualityOverrideRequest, 
        operator: str
    ) -> str:
        """Create quality control override"""
        override_id = f"quality_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{request.content_id}"
        
        override = OverrideRecord(
            id=override_id,
            type=OverrideType.QUALITY_OVERRIDE,
            status=OverrideStatus.PENDING,
            operator=operator,
            reason=request.reason,
            target_service=None,
            target_client=None,
            parameters={
                "content_id": request.content_id,
                "action": request.override_action,
                "quality_threshold": request.quality_threshold,
                "manual_review_required": request.manual_review_required
            },
            created_at=datetime.utcnow(),
            expires_at=None,  # Quality overrides don't expire automatically
            applied_at=None,
            cancelled_at=None,
            metadata={}
        )
        
        # Store and execute override
        await self._store_override(override)
        success = await self._execute_quality_override(request, override_id)
        
        if success:
            override.status = OverrideStatus.COMPLETED  # Quality overrides complete immediately
            override.applied_at = datetime.utcnow()
            await self._store_override(override)
            await self._notify_override_applied(override)
        
        return override_id
    
    async def cancel_override(self, override_id: str, operator: str, reason: str) -> bool:
        """Cancel an active override"""
        if override_id not in self.override_records:
            raise HTTPException(status_code=404, detail="Override not found")
        
        override = self.override_records[override_id]
        
        if override.status not in [OverrideStatus.PENDING, OverrideStatus.ACTIVE]:
            raise HTTPException(status_code=400, detail="Override cannot be cancelled")
        
        # Execute cancellation
        success = await self._execute_override_cancellation(override)
        
        if success:
            override.status = OverrideStatus.CANCELLED
            override.cancelled_at = datetime.utcnow()
            override.metadata["cancelled_by"] = operator
            override.metadata["cancellation_reason"] = reason
            
            await self._store_override(override)
            await self._notify_override_cancelled(override)
            
            # Remove from active tracking
            if override.target_service and override.target_service in self.active_overrides:
                if override_id in self.active_overrides[override.target_service]:
                    self.active_overrides[override.target_service].remove(override_id)
        
        return success
    
    async def _execute_service_control(
        self, 
        request: ServiceControlRequest, 
        override_id: str
    ) -> bool:
        """Execute service control action"""
        try:
            service_endpoint = f"http://{request.service_name}:8000"
            
            if request.action == "stop":
                # Graceful service shutdown
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{service_endpoint}/admin/shutdown",
                        json={"reason": request.reason, "override_id": override_id}
                    )
                    return response.status_code == 200
                    
            elif request.action == "start":
                # Service startup (would integrate with container orchestration)
                # Implementation would depend on deployment system
                await self._restart_service_container(request.service_name)
                return True
                
            elif request.action == "restart":
                # Service restart
                await self._restart_service_container(request.service_name)
                return True
                
            elif request.action == "configure":
                # Runtime configuration update
                async with httpx.AsyncClient() as client:
                    response = await client.put(
                        f"{service_endpoint}/admin/config",
                        json={
                            "configuration": request.parameters,
                            "override_id": override_id
                        }
                    )
                    return response.status_code == 200
            
            return False
            
        except Exception as e:
            self.logger.error(f"Service control execution failed: {str(e)}")
            return False
    
    async def _execute_processing_override(
        self, 
        request: ProcessingOverrideRequest, 
        override_id: str
    ) -> bool:
        """Execute processing pipeline override"""
        try:
            # Implementation would integrate with processing orchestrator
            override_config = {
                "override_id": override_id,
                "type": request.override_type,
                "client_id": request.client_id,
                "video_id": request.video_id,
                "parameters": request.parameters
            }
            
            # Send override to processing orchestrator
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "http://processing-orchestrator:8000/override",
                    json=override_config
                )
                return response.status_code == 200
                
        except Exception as e:
            self.logger.error(f"Processing override execution failed: {str(e)}")
            return False
    
    async def _execute_quality_override(
        self, 
        request: QualityOverrideRequest, 
        override_id: str
    ) -> bool:
        """Execute quality control override"""
        try:
            # Implementation would integrate with quality control system
            quality_action = {
                "override_id": override_id,
                "content_id": request.content_id,
                "action": request.override_action,
                "quality_threshold": request.quality_threshold,
                "manual_review": request.manual_review_required
            }
            
            # Send to quality control service
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "http://quality-control:8000/override",
                    json=quality_action
                )
                return response.status_code == 200
                
        except Exception as e:
            self.logger.error(f"Quality override execution failed: {str(e)}")
            return False
    
    async def _execute_override_cancellation(self, override: OverrideRecord) -> bool:
        """Execute override cancellation"""
        try:
            if override.type == OverrideType.SERVICE_CONTROL:
                # Reverse service control action if needed
                return await self._reverse_service_control(override)
            
            elif override.type in [OverrideType.PROCESSING_HALT, OverrideType.CLIENT_PRIORITY]:
                # Cancel processing override
                async with httpx.AsyncClient() as client:
                    response = await client.delete(
                        f"http://processing-orchestrator:8000/override/{override.id}"
                    )
                    return response.status_code == 200
            
            return True
            
        except Exception as e:
            self.logger.error(f"Override cancellation failed: {str(e)}")
            return False
    
    async def _reverse_service_control(self, override: OverrideRecord) -> bool:
        """Reverse service control action"""
        # Implementation would depend on the original action
        # This is a placeholder for reversal logic
        return True
    
    async def _restart_service_container(self, service_name: str):
        """Restart service container (integrates with orchestration)"""
        # This would integrate with Docker/Kubernetes API
        # Placeholder implementation
        pass
    
    async def _store_override(self, override: OverrideRecord):
        """Store override record in Redis"""
        key = f"override:{override.id}"
        data = asdict(override)
        
        # Convert datetime objects to ISO format
        for field in ["created_at", "expires_at", "applied_at", "cancelled_at"]:
            if data[field]:
                if isinstance(data[field], datetime):
                    data[field] = data[field].isoformat()
        
        # Convert enums to strings
        data["type"] = data["type"].value
        data["status"] = data["status"].value
        
        await self.redis_client.set(key, json.dumps(data))
        self.override_records[override.id] = override
    
    async def _notify_override_applied(self, override: OverrideRecord):
        """Send notification that override was applied"""
        notification = {
            "type": "override_applied",
            "override_id": override.id,
            "operator": override.operator,
            "service": override.target_service,
            "client": override.target_client,
            "reason": override.reason,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Send to notification channels (Slack, email, etc.)
        for channel in self.notification_channels:
            await channel.send(notification)
    
    async def _notify_override_cancelled(self, override: OverrideRecord):
        """Send notification that override was cancelled"""
        notification = {
            "type": "override_cancelled",
            "override_id": override.id,
            "cancelled_by": override.metadata.get("cancelled_by"),
            "reason": override.metadata.get("cancellation_reason"),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        for channel in self.notification_channels:
            await channel.send(notification)
    
    async def _start_background_tasks(self):
        """Start background monitoring tasks"""
        asyncio.create_task(self._monitor_override_expiration())
        asyncio.create_task(self._cleanup_expired_overrides())
    
    async def _monitor_override_expiration(self):
        """Monitor and expire overrides"""
        while True:
            try:
                current_time = datetime.utcnow()
                
                for override_id, override in self.override_records.items():
                    if (override.status == OverrideStatus.ACTIVE and 
                        override.expires_at and 
                        current_time > override.expires_at):
                        
                        # Expire the override
                        override.status = OverrideStatus.EXPIRED
                        await self._store_override(override)
                        await self._execute_override_cancellation(override)
                        
                        self.logger.info(f"Override {override_id} expired")
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                self.logger.error(f"Override expiration monitoring failed: {str(e)}")
                await asyncio.sleep(60)
    
    async def _cleanup_expired_overrides(self):
        """Cleanup old override records"""
        while True:
            try:
                cutoff_time = datetime.utcnow() - timedelta(days=30)  # Keep 30 days
                
                expired_keys = []
                for override_id, override in self.override_records.items():
                    if override.created_at < cutoff_time and override.status in [
                        OverrideStatus.COMPLETED, OverrideStatus.CANCELLED, OverrideStatus.EXPIRED
                    ]:
                        expired_keys.append(override_id)
                
                # Remove from memory and Redis
                for override_id in expired_keys:
                    await self.redis_client.delete(f"override:{override_id}")
                    del self.override_records[override_id]
                
                if expired_keys:
                    self.logger.info(f"Cleaned up {len(expired_keys)} expired overrides")
                
                await asyncio.sleep(3600 * 24)  # Cleanup daily
                
            except Exception as e:
                self.logger.error(f"Override cleanup failed: {str(e)}")
                await asyncio.sleep(3600)
    
    def get_active_overrides(self) -> List[Dict[str, Any]]:
        """Get all active overrides"""
        return [
            asdict(override) for override in self.override_records.values()
            if override.status == OverrideStatus.ACTIVE
        ]
    
    def get_override_history(
        self, 
        service_name: Optional[str] = None,
        client_id: Optional[str] = None,
        hours: int = 24
    ) -> List[Dict[str, Any]]:
        """Get override history"""
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        filtered_overrides = []
        for override in self.override_records.values():
            if override.created_at < cutoff_time:
                continue
                
            if service_name and override.target_service != service_name:
                continue
                
            if client_id and override.target_client != client_id:
                continue
                
            filtered_overrides.append(asdict(override))
        
        return filtered_overrides


# Global override controller instance
override_controller = OverrideController()