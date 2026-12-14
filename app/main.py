
import logging
import time

from fastapi import FastAPI, Request

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True,
)

logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Docker FastAPI Application",
    description="FastAPI application with Docker and PostgreSQL",
    version="1.0.0",
)

# In-memory metrics
total_requests = 0
successful_requests = 0
failed_requests = 0
total_latency = 0.0


# Request logging and latency middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    global total_requests
    global successful_requests
    global failed_requests
    global total_latency

    start_time = time.perf_counter()
    total_requests += 1

    logger.info(
        "Incoming request: %s %s",
        request.method,
        request.url.path,
    )

    try:
        response = await call_next(request)

        latency = (time.perf_counter() - start_time) * 1000
        total_latency += latency

        if response.status_code < 400:
            successful_requests += 1
        else:
            failed_requests += 1

        response.headers["X-Process-Time-ms"] = f"{latency:.2f}"

        logger.info(
            "Request completed: %s %s | Status: %s | Latency: %.2f ms",
            request.method,
            request.url.path,
            response.status_code,
            latency,
        )

        return response

    except Exception:
        latency = (time.perf_counter() - start_time) * 1000
        total_latency += latency
        failed_requests += 1

        logger.exception(
            "Request failed: %s %s | Latency: %.2f ms",
            request.method,
            request.url.path,
            latency,
        )

        raise


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "FastAPI application is running!",
        "status": "success",
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Metrics endpoint
@app.get("/metrics")
def get_metrics():
    average_latency = (
        total_latency / total_requests
        if total_requests > 0
        else 0
    )

    return {
        "total_requests": total_requests,
        "successful_requests": successful_requests,
        "failed_requests": failed_requests,
        "average_latency_ms": round(average_latency, 2),
    }
