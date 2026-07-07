import time
import os
import json
import datetime
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

class AuditLogMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, log_dir: str = "logs"):
        super().__init__(app)
        self.log_filepath = os.path.join(log_dir, "audit.log")
        os.makedirs(log_dir, exist_ok=True)

    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        process_time = time.time() - start_time
        
        # Collect audit attributes
        log_entry = {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "method": request.method,
            "url": str(request.url),
            "client_ip": request.client.host if request.client else "unknown",
            "status_code": response.status_code,
            "latency_ms": round(process_time * 1000, 2),
            "user_agent": request.headers.get("user-agent", "unknown")
        }

        # Write entry to file
        try:
            with open(self.log_filepath, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry) + "\n")
        except Exception as e:
            print(f"[AUDIT LOG ERROR] Failed to write entry: {str(e)}")
            
        return response
