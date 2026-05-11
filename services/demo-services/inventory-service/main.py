import asyncio
import json
import logging
import random
import time
from contextlib import asynccontextmanager
from typing import Optional

import structlog
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from pydantic import BaseModel

# Configure structured logging
logging.basicConfig(level=logging.INFO)
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Configure OpenTelemetry
trace.set_tracer_provider(TracerProvider())
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter(endpoint="http://localhost:4317", insecure=True))
)
tracer = trace.get_tracer(__name__)

# Models
class InventoryCheckRequest(BaseModel):
    items: list[dict]

class InventoryCheckResponse(BaseModel):
    available: bool
    items: list[dict]

# Global failure simulation
FAILURE_MODE = {
    "service_unavailable": False,
    "high_latency": False,
    "insufficient_stock": False
}

# Mock inventory data
MOCK_INVENTORY = {
    "item_1": {"stock": 100, "reserved": 0},
    "item_2": {"stock": 50, "reserved": 0},
    "item_3": {"stock": 25, "reserved": 0},
    "item_4": {"stock": 0, "reserved": 0},  # Out of stock
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    FastAPIInstrumentor.instrument_app(app)
    logger.info("inventory_service_started", service="inventory-service", port=8003)
    yield
    # Shutdown
    logger.info("inventory_service_stopped", service="inventory-service")

app = FastAPI(
    title="Inventory Service",
    description="Demo inventory service for GhostTrace",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time

    logger.info(
        "request_completed",
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        duration=process_time,
        service="inventory-service"
    )
    return response

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "inventory-service"}

@app.post("/inventory/check", response_model=InventoryCheckResponse)
async def check_inventory(request: InventoryCheckRequest):
    with tracer.start_as_current_span("check_inventory") as span:
        span.set_attribute("inventory.items_count", len(request.items))

        logger.info(
            "inventory_check_started",
            items_count=len(request.items),
            service="inventory-service"
        )

        # Simulate service unavailable
        if FAILURE_MODE["service_unavailable"]:
            logger.error("inventory_service_unavailable", service="inventory-service")
            raise HTTPException(status_code=503, detail="Inventory service unavailable")

        # Simulate high latency
        if FAILURE_MODE["high_latency"]:
            logger.warning("inventory_high_latency_simulated", service="inventory-service")
            await asyncio.sleep(5)

        # Check inventory for each item
        available_items = []
        all_available = True

        for item in request.items:
            item_id = item.get("id")
            quantity = item.get("quantity", 1)

            if item_id not in MOCK_INVENTORY:
                logger.warning("item_not_found", item_id=item_id, service="inventory-service")
                all_available = False
                available_items.append({
                    "id": item_id,
                    "available": False,
                    "reason": "item_not_found"
                })
                continue

            inventory_data = MOCK_INVENTORY[item_id]
            available_stock = inventory_data["stock"] - inventory_data["reserved"]

            if FAILURE_MODE["insufficient_stock"] or available_stock < quantity:
                logger.warning(
                    "insufficient_stock",
                    item_id=item_id,
                    requested=quantity,
                    available=available_stock,
                    service="inventory-service"
                )
                all_available = False
                available_items.append({
                    "id": item_id,
                    "available": False,
                    "available_stock": available_stock,
                    "requested": quantity
                })
            else:
                available_items.append({
                    "id": item_id,
                    "available": True,
                    "available_stock": available_stock
                })

        # Simulate occasional random failures
        if random.random() < 0.03:  # 3% random failure rate
            logger.error("inventory_check_failed", error="random_failure", service="inventory-service")
            raise HTTPException(status_code=500, detail="Inventory check failed")

        logger.info(
            "inventory_check_completed",
            all_available=all_available,
            service="inventory-service"
        )

        return InventoryCheckResponse(
            available=all_available,
            items=available_items
        )

@app.get("/inventory/stock/{item_id}")
async def get_stock(item_id: str):
    """Get current stock for an item"""
    if item_id not in MOCK_INVENTORY:
        raise HTTPException(status_code=404, detail="Item not found")

    inventory_data = MOCK_INVENTORY[item_id]
    return {
        "item_id": item_id,
        "total_stock": inventory_data["stock"],
        "reserved": inventory_data["reserved"],
        "available": inventory_data["stock"] - inventory_data["reserved"]
    }

# Failure simulation endpoints
@app.post("/simulate/failure/{failure_type}")
async def simulate_failure(failure_type: str):
    """Simulate various types of inventory failures"""
    if failure_type in FAILURE_MODE:
        FAILURE_MODE[failure_type] = True
        logger.warning("failure_mode_enabled", type=failure_type, service="inventory-service")
        return {"status": "failure_mode_enabled", "type": failure_type}
    else:
        raise HTTPException(status_code=400, detail="Unknown failure type")

@app.post("/simulate/recovery")
async def simulate_recovery():
    """Disable all failure modes"""
    FAILURE_MODE.update({k: False for k in FAILURE_MODE})
    logger.info("all_failure_modes_disabled", service="inventory-service")
    return {"status": "all_failure_modes_disabled"}

@app.get("/metrics")
async def get_metrics():
    """Return mock metrics for monitoring"""
    return {
        "service": "inventory-service",
        "metrics": {
            "total_inventory_checks": random.randint(500, 2000),
            "success_rate": random.uniform(0.90, 0.99),
            "average_check_time": random.uniform(0.1, 1.0),
            "out_of_stock_rate": random.uniform(0.01, 0.10)
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)