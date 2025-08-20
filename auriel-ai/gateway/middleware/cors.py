"""
CORS Middleware for AurielAI Gateway

Handles Cross-Origin Resource Sharing for elite client applications.
Provides secure CORS configuration with domain whitelisting and credential handling.
"""

from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from typing import List, Dict, Optional, Set
import re


class EliteCORSConfig:
    """CORS configuration for elite clients"""
    
    # Allowed origins for elite clients
    ELITE_ORIGINS = [
        "https://elite-client-1.aurielai.com",
        "https://elite-client-2.aurielai.com", 
        "https://premium-studios.com",
        "https://dashboard.aurielai.com",
        "https://admin.aurielai.com"
    ]
    
    # Development origins (only for non-production)
    DEV_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "https://localhost:3000"
    ]
    
    # Allowed methods
    ALLOWED_METHODS = [
        "GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"
    ]
    
    # Allowed headers
    ALLOWED_HEADERS = [
        "Authorization",
        "Content-Type",
        "Accept",
        "Origin",
        "User-Agent",
        "DNT",
        "Cache-Control",
        "X-Mx-ReqToken",
        "Keep-Alive",
        "X-Requested-With",
        "If-Modified-Since",
        "X-Client-ID",
        "X-API-Version",
        "X-Request-ID"
    ]
    
    # Headers to expose to client
    EXPOSE_HEADERS = [
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
        "X-RateLimit-Reset",
        "X-Response-Time",
        "X-Request-ID",
        "X-API-Version"
    ]


class AdvancedCORSMiddleware:
    """
    Advanced CORS middleware with dynamic origin validation and client-specific rules
    """
    
    def __init__(self, environment: str = "production"):
        self.environment = environment
        self.allowed_origins = self._get_allowed_origins()
        self.origin_patterns = self._compile_origin_patterns()
        self.client_specific_rules = self._load_client_rules()
    
    def _get_allowed_origins(self) -> Set[str]:
        """Get allowed origins based on environment"""
        origins = set(EliteCORSConfig.ELITE_ORIGINS)
        
        if self.environment in ["development", "staging"]:
            origins.update(EliteCORSConfig.DEV_ORIGINS)
        
        return origins
    
    def _compile_origin_patterns(self) -> List[re.Pattern]:
        """Compile regex patterns for dynamic origin matching"""
        patterns = [
            re.compile(r"https://[\w-]+\.aurielai\.com$"),  # AurielAI subdomains
            re.compile(r"https://[\w-]+\.elite-clients\.com$"),  # Elite client domains
        ]
        
        if self.environment in ["development", "staging"]:
            patterns.extend([
                re.compile(r"http://localhost:\d+$"),
                re.compile(r"https://localhost:\d+$"),
                re.compile(r"http://127\.0\.0\.1:\d+$")
            ])
        
        return patterns
    
    def _load_client_rules(self) -> Dict[str, Dict]:
        """Load client-specific CORS rules"""
        # Implementation placeholder for loading client-specific CORS rules
        # This would load from configuration or database
        return {
            "elite-corp": {
                "origins": ["https://app.elitecorp.com", "https://staging.elitecorp.com"],
                "credentials": True,
                "max_age": 86400
            },
            "premium-studios": {
                "origins": ["https://studio.premiummedia.com"],
                "credentials": True,
                "max_age": 3600
            }
        }
    
    def is_origin_allowed(self, origin: str, client_id: Optional[str] = None) -> bool:
        """Check if origin is allowed for the client"""
        # Check exact match first
        if origin in self.allowed_origins:
            return True
        
        # Check client-specific rules
        if client_id and client_id in self.client_specific_rules:
            client_origins = self.client_specific_rules[client_id].get("origins", [])
            if origin in client_origins:
                return True
        
        # Check pattern match
        for pattern in self.origin_patterns:
            if pattern.match(origin):
                return True
        
        return False
    
    def get_cors_headers(self, origin: str, method: str, client_id: Optional[str] = None) -> Dict[str, str]:
        """Get appropriate CORS headers for the request"""
        headers = {}
        
        if self.is_origin_allowed(origin, client_id):
            headers["Access-Control-Allow-Origin"] = origin
            headers["Access-Control-Allow-Methods"] = ", ".join(EliteCORSConfig.ALLOWED_METHODS)
            headers["Access-Control-Allow-Headers"] = ", ".join(EliteCORSConfig.ALLOWED_HEADERS)
            headers["Access-Control-Expose-Headers"] = ", ".join(EliteCORSConfig.EXPOSE_HEADERS)
            
            # Client-specific credentials and max-age
            if client_id and client_id in self.client_specific_rules:
                client_rules = self.client_specific_rules[client_id]
                if client_rules.get("credentials", False):
                    headers["Access-Control-Allow-Credentials"] = "true"
                headers["Access-Control-Max-Age"] = str(client_rules.get("max_age", 3600))
            else:
                headers["Access-Control-Allow-Credentials"] = "true"
                headers["Access-Control-Max-Age"] = "3600"
        
        return headers
    
    async def __call__(self, request: Request, call_next):
        """Process CORS for incoming request"""
        origin = request.headers.get("origin")
        method = request.method
        client_id = request.headers.get("x-client-id")
        
        # Handle preflight OPTIONS requests
        if method == "OPTIONS":
            if origin and self.is_origin_allowed(origin, client_id):
                cors_headers = self.get_cors_headers(origin, method, client_id)
                return Response(
                    status_code=200,
                    headers=cors_headers
                )
            else:
                return Response(status_code=403, content="CORS: Origin not allowed")
        
        # Process regular request
        response = await call_next(request)
        
        # Add CORS headers to response
        if origin:
            cors_headers = self.get_cors_headers(origin, method, client_id)
            for header, value in cors_headers.items():
                response.headers[header] = value
        
        return response


def get_standard_cors_middleware() -> CORSMiddleware:
    """Get standard FastAPI CORS middleware for basic setup"""
    return CORSMiddleware(
        allow_origins=list(EliteCORSConfig.ELITE_ORIGINS),
        allow_credentials=True,
        allow_methods=EliteCORSConfig.ALLOWED_METHODS,
        allow_headers=EliteCORSConfig.ALLOWED_HEADERS,
        expose_headers=EliteCORSConfig.EXPOSE_HEADERS,
        max_age=3600
    )


def get_advanced_cors_middleware(environment: str = "production") -> AdvancedCORSMiddleware:
    """Get advanced CORS middleware with elite client features"""
    return AdvancedCORSMiddleware(environment=environment)


# Pre-configured CORS middleware instances
cors_production = get_advanced_cors_middleware("production")
cors_development = get_advanced_cors_middleware("development")
cors_standard = get_standard_cors_middleware()