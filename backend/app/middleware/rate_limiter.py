from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from collections import defaultdict
from datetime import datetime, timedelta
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.requests = defaultdict(list)
        self.cleanup_interval = timedelta(hours=1)
        self.last_cleanup = datetime.now()
    
    async def dispatch(self, request: Request, call_next):
        if request.url.path in ["/health", "/ping", "/"]:
            return await call_next(request)
        
        client_ip = request.client.host
        now = datetime.now()
        
        if now - self.last_cleanup > self.cleanup_interval:
            self._cleanup()
        
        recent_requests = [
            req_time for req_time in self.requests[client_ip]
            if now - req_time < timedelta(minutes=1)
        ]
        
        if len(recent_requests) >= settings.RATE_LIMIT_PER_MINUTE:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later."
            )
        
        self.requests[client_ip].append(now)
        response = await call_next(request)
        return response
    
    def _cleanup(self):
        cutoff = datetime.now() - timedelta(hours=1)
        for ip in list(self.requests.keys()):
            self.requests[ip] = [
                req_time for req_time in self.requests[ip]
                if req_time > cutoff
            ]
            if not self.requests[ip]:
                del self.requests[ip]
        self.last_cleanup = datetime.now()
