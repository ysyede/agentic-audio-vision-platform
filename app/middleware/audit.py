import logging
import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("NexusGateway.Audit")


class AgentAuditMiddleware(BaseHTTPMiddleware):
    """
    High-performance middleware for auditing Agent requests and performance metrics.
    """

    async def dispatch(self, request: Request, call_next):
        # Capture pre-request state
        request_id = request.headers.get("X-Agent-Request-ID", "internal-task")
        start_time = time.time()

        # Execute request
        response = await call_next(request)

        # Post-request telemetry
        process_time = (time.time() - start_time) * 1000

        logger.info(
            f"AUDIT | ID: {request_id} | Client: {request.client.host} | "
            f"Path: {request.url.path} | Latency: {process_time:.2f}ms"
        )

        # Inject security headers into response
        response.headers["X-Nexus-Audit-Verified"] = "true"
        response.headers["X-Process-Time-MS"] = str(round(process_time, 2))

        return response
