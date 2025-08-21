"""
Rate Limiter Middleware for AurielAI Gateway

Implements sophisticated rate limiting with different strategies for elite clients.
Supports sliding window, token bucket, and leaky bucket algorithms.
"""

import time
import asyncio
from typing import Dict, Optional, Tuple
from fastapi import Request, HTTPException
from collections import defaultdict, deque
import redis
from datetime import datetime, timedelta


class RateLimitStrategy:
    """Rate limiting strategy enumeration"""
    SLIDING_WINDOW = "sliding_window"
    TOKEN_BUCKET = "token_bucket"
    LEAKY_BUCKET = "leaky_bucket"
    FIXED_WINDOW = "fixed_window"


class RateLimitRule:
    """Rate limit rule configuration"""
    def __init__(self, requests: int, window: int, strategy: str = RateLimitStrategy.SLIDING_WINDOW):
        self.requests = requests
        self.window = window  # in seconds
        self.strategy = strategy


class TokenBucket:
    """Token bucket implementation for rate limiting"""
    def __init__(self, capacity: int, refill_rate: float):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate
        self.last_refill = time.time()
    
    def consume(self, tokens: int = 1) -> bool:
        """Try to consume tokens, return True if successful"""
        self._refill()
        
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False
    
    def _refill(self):
        """Refill tokens based on time elapsed"""
        now = time.time()
        elapsed = now - self.last_refill
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
        self.last_refill = now


class SlidingWindow:
    """Sliding window implementation for rate limiting"""
    def __init__(self, limit: int, window: int):
        self.limit = limit
        self.window = window
        self.requests = deque()
    
    def is_allowed(self) -> bool:
        """Check if request is allowed under sliding window"""
        now = time.time()
        cutoff = now - self.window
        
        # Remove old requests
        while self.requests and self.requests[0] < cutoff:
            self.requests.popleft()
        
        if len(self.requests) < self.limit:
            self.requests.append(now)
            return True
        
        return False


class RateLimiter:
    """
    Advanced rate limiter with multiple strategies and Redis backing
    Provides distributed rate limiting across multiple gateway instances
    """
    
    def __init__(self, redis_client: Optional[redis.Redis] = None):
        self.redis = redis_client
        self.local_buckets: Dict[str, TokenBucket] = {}
        self.local_windows: Dict[str, SlidingWindow] = {}
        self.rules: Dict[str, RateLimitRule] = self._default_rules()
    
    def _default_rules(self) -> Dict[str, RateLimitRule]:
        """Default rate limiting rules for different client tiers"""
        return {
            "platinum": RateLimitRule(10000, 3600),  # 10k requests per hour
            "gold": RateLimitRule(5000, 3600),       # 5k requests per hour
            "silver": RateLimitRule(2000, 3600),     # 2k requests per hour
            "trial": RateLimitRule(100, 3600),       # 100 requests per hour
            "global": RateLimitRule(50000, 60),      # 50k requests per minute globally
            "per_service": RateLimitRule(1000, 60),  # 1k per service per minute
            "burst": RateLimitRule(100, 1)           # 100 requests per second burst
        }
    
    async def is_allowed(self, key: str, rule_name: str) -> Tuple[bool, Dict[str, any]]:
        """
        Check if request is allowed under specified rule
        Returns (allowed, metadata) tuple
        """
        rule = self.rules.get(rule_name)
        if not rule:
            return True, {"error": "Unknown rule"}
        
        if rule.strategy == RateLimitStrategy.TOKEN_BUCKET:
            return await self._check_token_bucket(key, rule)
        elif rule.strategy == RateLimitStrategy.SLIDING_WINDOW:
            return await self._check_sliding_window(key, rule)
        elif rule.strategy == RateLimitStrategy.LEAKY_BUCKET:
            return await self._check_leaky_bucket(key, rule)
        else:
            return await self._check_fixed_window(key, rule)
    
    async def _check_token_bucket(self, key: str, rule: RateLimitRule) -> Tuple[bool, Dict[str, any]]:
        """Check token bucket rate limit"""
        bucket_key = f"bucket:{key}"
        
        if self.redis:
            # Distributed token bucket using Redis
            return await self._redis_token_bucket(bucket_key, rule)
        else:
            # Local token bucket
            if bucket_key not in self.local_buckets:
                self.local_buckets[bucket_key] = TokenBucket(
                    rule.requests, rule.requests / rule.window
                )
            
            bucket = self.local_buckets[bucket_key]
            allowed = bucket.consume(1)
            
            return allowed, {
                "tokens_remaining": int(bucket.tokens),
                "refill_rate": bucket.refill_rate,
                "strategy": "token_bucket"
            }
    
    async def _check_sliding_window(self, key: str, rule: RateLimitRule) -> Tuple[bool, Dict[str, any]]:
        """Check sliding window rate limit"""
        window_key = f"window:{key}"
        
        if self.redis:
            return await self._redis_sliding_window(window_key, rule)
        else:
            if window_key not in self.local_windows:
                self.local_windows[window_key] = SlidingWindow(rule.requests, rule.window)
            
            window = self.local_windows[window_key]
            allowed = window.is_allowed()
            
            return allowed, {
                "requests_remaining": rule.requests - len(window.requests),
                "window_size": rule.window,
                "strategy": "sliding_window"
            }
    
    async def _check_leaky_bucket(self, key: str, rule: RateLimitRule) -> Tuple[bool, Dict[str, any]]:
        """Check leaky bucket rate limit"""
        # Implementation placeholder for leaky bucket
        # Would implement bucket with constant drain rate
        return True, {"strategy": "leaky_bucket"}
    
    async def _check_fixed_window(self, key: str, rule: RateLimitRule) -> Tuple[bool, Dict[str, any]]:
        """Check fixed window rate limit"""
        # Implementation placeholder for fixed window
        # Would track requests per fixed time window
        return True, {"strategy": "fixed_window"}
    
    async def _redis_token_bucket(self, key: str, rule: RateLimitRule) -> Tuple[bool, Dict[str, any]]:
        """Redis-backed token bucket implementation"""
        # Lua script for atomic token bucket operations
        lua_script = """
        local key = KEYS[1]
        local capacity = tonumber(ARGV[1])
        local refill_rate = tonumber(ARGV[2])
        local tokens_requested = tonumber(ARGV[3])
        local current_time = tonumber(ARGV[4])
        
        local bucket = redis.call('HMGET', key, 'tokens', 'last_refill')
        local tokens = tonumber(bucket[1]) or capacity
        local last_refill = tonumber(bucket[2]) or current_time
        
        -- Refill tokens
        local elapsed = current_time - last_refill
        tokens = math.min(capacity, tokens + elapsed * refill_rate)
        
        if tokens >= tokens_requested then
            tokens = tokens - tokens_requested
            redis.call('HMSET', key, 'tokens', tokens, 'last_refill', current_time)
            redis.call('EXPIRE', key, 3600)  -- 1 hour expiry
            return {1, tokens}
        else
            redis.call('HMSET', key, 'tokens', tokens, 'last_refill', current_time)
            redis.call('EXPIRE', key, 3600)
            return {0, tokens}
        end
        """
        
        try:
            result = await self.redis.eval(
                lua_script, 1, key,
                rule.requests,
                rule.requests / rule.window,
                1,
                time.time()
            )
            
            allowed = result[0] == 1
            tokens_remaining = result[1]
            
            return allowed, {
                "tokens_remaining": int(tokens_remaining),
                "capacity": rule.requests,
                "strategy": "token_bucket_redis"
            }
            
        except Exception as e:
            # Fallback to local bucket on Redis error
            return await self._check_token_bucket(key, rule)
    
    async def _redis_sliding_window(self, key: str, rule: RateLimitRule) -> Tuple[bool, Dict[str, any]]:
        """Redis-backed sliding window implementation"""
        lua_script = """
        local key = KEYS[1]
        local limit = tonumber(ARGV[1])
        local window = tonumber(ARGV[2])
        local current_time = tonumber(ARGV[3])
        local cutoff_time = current_time - window
        
        -- Remove old entries
        redis.call('ZREMRANGEBYSCORE', key, 0, cutoff_time)
        
        -- Count current entries
        local count = redis.call('ZCARD', key)
        
        if count < limit then
            -- Add current request
            redis.call('ZADD', key, current_time, current_time)
            redis.call('EXPIRE', key, window + 10)
            return {1, limit - count - 1}
        else
            return {0, 0}
        end
        """
        
        try:
            result = await self.redis.eval(
                lua_script, 1, key,
                rule.requests,
                rule.window,
                time.time()
            )
            
            allowed = result[0] == 1
            remaining = result[1]
            
            return allowed, {
                "requests_remaining": int(remaining),
                "window_size": rule.window,
                "strategy": "sliding_window_redis"
            }
            
        except Exception as e:
            # Fallback to local window on Redis error
            return await self._check_sliding_window(key, rule)
    
    def add_rule(self, name: str, rule: RateLimitRule):
        """Add custom rate limiting rule"""
        self.rules[name] = rule
    
    def get_rule(self, name: str) -> Optional[RateLimitRule]:
        """Get rate limiting rule by name"""
        return self.rules.get(name)


# Global rate limiter instance
rate_limiter = RateLimiter()


async def apply_rate_limiting(request: Request, client_tier: str) -> Dict[str, any]:
    """
    Apply rate limiting based on client tier and request characteristics
    Returns rate limiting metadata or raises HTTPException
    """
    client_key = f"client:{request.client.host}:{client_tier}"
    service_key = f"service:{request.url.path.split('/')[2] if len(request.url.path.split('/')) > 2 else 'unknown'}"
    global_key = "global"
    
    # Check multiple rate limit levels
    checks = [
        (client_key, client_tier),
        (service_key, "per_service"),
        (global_key, "global"),
        (client_key, "burst")
    ]
    
    metadata = {}
    
    for key, rule_name in checks:
        allowed, check_metadata = await rate_limiter.is_allowed(key, rule_name)
        metadata[f"{rule_name}_check"] = check_metadata
        
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded for {rule_name}",
                headers={
                    "X-RateLimit-Limit": str(rate_limiter.rules[rule_name].requests),
                    "X-RateLimit-Window": str(rate_limiter.rules[rule_name].window),
                    "X-RateLimit-Remaining": "0",
                    "Retry-After": str(rate_limiter.rules[rule_name].window)
                }
            )
    
    return metadata