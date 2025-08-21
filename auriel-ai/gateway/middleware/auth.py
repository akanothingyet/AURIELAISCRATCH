"""
Authentication Middleware for AurielAI Gateway

Provides elite client authentication, authorization, and API key management.
Supports multiple authentication methods including JWT tokens, API keys, and OAuth.
"""

from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Optional, List
import jwt
import hashlib
import time
from datetime import datetime, timedelta
import httpx


class AuthConfig:
    """Authentication configuration"""
    JWT_SECRET = "aurielai-elite-secret-key"
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRATION_HOURS = 24
    RATE_LIMIT_REQUESTS = 1000  # requests per hour
    RATE_LIMIT_WINDOW = 3600  # 1 hour in seconds


class ClientTier:
    """Elite client tier definitions"""
    PLATINUM = "platinum"
    GOLD = "gold" 
    SILVER = "silver"
    TRIAL = "trial"


class EliteClient:
    """Elite client data model"""
    def __init__(self, client_id: str, tier: str, api_key: str, name: str):
        self.client_id = client_id
        self.tier = tier
        self.api_key = api_key
        self.name = name
        self.rate_limits = self._get_rate_limits()
        self.permissions = self._get_permissions()
    
    def _get_rate_limits(self) -> Dict[str, int]:
        """Get rate limits based on client tier"""
        limits = {
            ClientTier.PLATINUM: {"requests_per_hour": 10000, "concurrent_requests": 50},
            ClientTier.GOLD: {"requests_per_hour": 5000, "concurrent_requests": 25},
            ClientTier.SILVER: {"requests_per_hour": 2000, "concurrent_requests": 10},
            ClientTier.TRIAL: {"requests_per_hour": 100, "concurrent_requests": 2}
        }
        return limits.get(self.tier, limits[ClientTier.TRIAL])
    
    def _get_permissions(self) -> List[str]:
        """Get permissions based on client tier"""
        permissions = {
            ClientTier.PLATINUM: ["all_services", "priority_processing", "custom_models", "analytics"],
            ClientTier.GOLD: ["standard_services", "priority_processing", "analytics"],
            ClientTier.SILVER: ["standard_services", "analytics"],
            ClientTier.TRIAL: ["basic_services"]
        }
        return permissions.get(self.tier, permissions[ClientTier.TRIAL])


class AuthenticationManager:
    """Manages authentication and authorization for elite clients"""
    
    def __init__(self):
        self.clients: Dict[str, EliteClient] = {}
        self.rate_limit_tracker: Dict[str, Dict[str, int]] = {}
        self._load_elite_clients()
    
    def _load_elite_clients(self):
        """Load elite client configurations"""
        # Implementation placeholder for loading client configs
        # This would load from database or configuration files
        
        # Sample elite clients
        self.clients = {
            "client_platinum_1": EliteClient("client_platinum_1", ClientTier.PLATINUM, 
                                           "pk_live_platinum_key_123", "Elite Corp"),
            "client_gold_1": EliteClient("client_gold_1", ClientTier.GOLD,
                                       "pk_live_gold_key_456", "Premium Studios"),
            "client_silver_1": EliteClient("client_silver_1", ClientTier.SILVER,
                                         "pk_live_silver_key_789", "Standard Media")
        }
    
    async def authenticate_api_key(self, api_key: str) -> Optional[EliteClient]:
        """Authenticate client using API key"""
        for client in self.clients.values():
            if client.api_key == api_key:
                return client
        return None
    
    async def authenticate_jwt(self, token: str) -> Optional[EliteClient]:
        """Authenticate client using JWT token"""
        try:
            payload = jwt.decode(token, AuthConfig.JWT_SECRET, algorithms=[AuthConfig.JWT_ALGORITHM])
            client_id = payload.get("client_id")
            
            if client_id and client_id in self.clients:
                return self.clients[client_id]
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token has expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        return None
    
    async def create_jwt_token(self, client: EliteClient) -> str:
        """Create JWT token for authenticated client"""
        payload = {
            "client_id": client.client_id,
            "tier": client.tier,
            "permissions": client.permissions,
            "exp": datetime.utcnow() + timedelta(hours=AuthConfig.JWT_EXPIRATION_HOURS),
            "iat": datetime.utcnow()
        }
        
        return jwt.encode(payload, AuthConfig.JWT_SECRET, algorithm=AuthConfig.JWT_ALGORITHM)
    
    async def check_rate_limit(self, client: EliteClient, request_path: str) -> bool:
        """Check if client has exceeded rate limits"""
        current_time = int(time.time())
        window_start = current_time - AuthConfig.RATE_LIMIT_WINDOW
        
        client_tracker = self.rate_limit_tracker.setdefault(client.client_id, {})
        
        # Clean old requests
        client_tracker = {
            timestamp: count for timestamp, count in client_tracker.items()
            if int(timestamp) > window_start
        }
        
        # Count requests in current window
        total_requests = sum(client_tracker.values())
        
        if total_requests >= client.rate_limits["requests_per_hour"]:
            return False
        
        # Add current request
        current_minute = str(current_time // 60 * 60)
        client_tracker[current_minute] = client_tracker.get(current_minute, 0) + 1
        self.rate_limit_tracker[client.client_id] = client_tracker
        
        return True
    
    async def check_permission(self, client: EliteClient, service_name: str) -> bool:
        """Check if client has permission to access specific service"""
        if "all_services" in client.permissions:
            return True
        
        # Map services to permission levels
        service_permissions = {
            "basic_services": ["scene-detector", "thumbnail-generator"],
            "standard_services": ["scene-detector", "thumbnail-generator", "object-tracking", 
                                "face-emotion", "speech-to-text", "music-detection"],
            "premium_services": ["advanced-analyzer", "trend-predictor", "performance-optimizer"]
        }
        
        for permission in client.permissions:
            if permission in service_permissions:
                if service_name in service_permissions[permission]:
                    return True
        
        return False


# Initialize authentication manager
auth_manager = AuthenticationManager()
security = HTTPBearer()


async def authenticate_request(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> EliteClient:
    """
    Authenticate incoming request using token or API key
    Returns authenticated elite client or raises HTTPException
    """
    token = credentials.credentials
    
    # Try JWT authentication first
    if token.startswith("eyJ"):  # JWT tokens start with eyJ
        client = await auth_manager.authenticate_jwt(token)
        if client:
            return client
    
    # Try API key authentication
    client = await auth_manager.authenticate_api_key(token)
    if client:
        return client
    
    raise HTTPException(status_code=401, detail="Invalid authentication credentials")


async def authorize_request(
    request: Request,
    client: EliteClient = Depends(authenticate_request)
) -> EliteClient:
    """
    Authorize request based on client permissions and rate limits
    """
    # Check rate limits
    if not await auth_manager.check_rate_limit(client, request.url.path):
        raise HTTPException(
            status_code=429, 
            detail=f"Rate limit exceeded for {client.tier} tier"
        )
    
    # Extract service name from request path
    path_parts = request.url.path.strip("/").split("/")
    if len(path_parts) >= 3:
        service_name = path_parts[2]  # Assuming /api/v1/service-name format
        
        if not await auth_manager.check_permission(client, service_name):
            raise HTTPException(
                status_code=403,
                detail=f"Insufficient permissions for service: {service_name}"
            )
    
    return client


async def get_client_context(client: EliteClient = Depends(authorize_request)) -> Dict[str, any]:
    """
    Get client context for request processing
    Includes client tier, permissions, and processing preferences
    """
    return {
        "client_id": client.client_id,
        "tier": client.tier,
        "permissions": client.permissions,
        "rate_limits": client.rate_limits,
        "processing_priority": "high" if client.tier in [ClientTier.PLATINUM, ClientTier.GOLD] else "normal"
    }