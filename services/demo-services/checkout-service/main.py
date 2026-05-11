import asyncio
import json
import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Optional

import httpx
import structlog
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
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
class CheckoutRequest(BaseModel):
    user_id: str
    items: list[dict]
    payment_method: str

class CheckoutResponse(BaseModel):
    order_id: str
    status: str
    total_amount: float

# Global failure simulation
FAILURE_MODE = {
    "payment_timeout": False,
    "inventory_unavailable": False,
    "high_latency": False
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    FastAPIInstrumentor.instrument_app(app)
    HTTPXClientInstrumentor.instrument()
    logger.info("checkout_service_started", service="checkout-service", port=8001)
    yield
    # Shutdown
    logger.info("checkout_service_stopped", service="checkout-service")

app = FastAPI(
    title="Checkout Service",
    description="Demo checkout service for GhostTrace",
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
        service="checkout-service"
    )
    return response

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "checkout-service"}

@app.post("/checkout", response_model=CheckoutResponse)
async def checkout(request: CheckoutRequest):
    with tracer.start_as_current_span("checkout_process") as span:
        order_id = str(uuid.uuid4())
        span.set_attribute("order.id", order_id)
        span.set_attribute("user.id", request.user_id)
        span.set_attribute("checkout.items_count", len(request.items))

        logger.info(
            "checkout_started",
            order_id=order_id,
            user_id=request.user_id,
            items_count=len(request.items),
            service="checkout-service"
        )

        # Calculate total
        total_amount = sum(item.get("price", 0) * item.get("quantity", 1) for item in request.items)

        # Check inventory
        try:
            await check_inventory(request.items)
        except Exception as e:
            logger.error(
                "inventory_check_failed",
                order_id=order_id,
                error=str(e),
                service="checkout-service"
            )
            raise HTTPException(status_code=400, detail="Inventory check failed")

        # Process payment
        try:
            await process_payment(order_id, total_amount, request.payment_method)
        except Exception as e:
            logger.error(
                "payment_failed",
                order_id=order_id,
                error=str(e),
                service="checkout-service"
            )
            raise HTTPException(status_code=402, detail="Payment failed")

        logger.info(
            "checkout_completed",
            order_id=order_id,
            total_amount=total_amount,
            service="checkout-service"
        )

        return CheckoutResponse(
            order_id=order_id,
            status="completed",
            total_amount=total_amount
        )

async def check_inventory(items: list[dict]):
    """Check inventory availability"""
    with tracer.start_as_current_span("check_inventory"):
        if FAILURE_MODE["inventory_unavailable"]:
            logger.warning("inventory_service_unavailable", service="checkout-service")
            raise Exception("Inventory service unavailable")

        async with httpx.AsyncClient(timeout=5.0) as client:
            try:
                response = await client.post(
                    "http://inventory-service:8003/inventory/check",
                    json={"items": items}
                )
                response.raise_for_status()
                logger.info("inventory_check_success", service="checkout-service")
            except httpx.TimeoutException:
                logger.error("inventory_timeout", service="checkout-service")
                raise Exception("Inventory service timeout")
            except httpx.HTTPStatusError as e:
                logger.error("inventory_error", status_code=e.response.status_code, service="checkout-service")
                raise Exception(f"Inventory service error: {e.response.status_code}")

async def process_payment(order_id: str, amount: float, payment_method: str):
    """Process payment"""
    with tracer.start_as_current_span("process_payment") as span:
        span.set_attribute("payment.amount", amount)
        span.set_attribute("payment.method", payment_method)

        if FAILURE_MODE["payment_timeout"]:
            logger.warning("payment_service_timeout_simulated", order_id=order_id, service="checkout-service")
            await asyncio.sleep(10)  # Simulate timeout
            raise Exception("Payment service timeout")

        if FAILURE_MODE["high_latency"]:
            logger.warning("payment_high_latency_simulated", order_id=order_id, service="checkout-service")
            await asyncio.sleep(3)  # Simulate high latency

        async with httpx.AsyncClient(timeout=5.0) as client:
            try:
                response = await client.post(
                    "http://payment-service:8002/payment/process",
                    json={
                        "order_id": order_id,
                        "amount": amount,
                        "payment_method": payment_method
                    }
                )
                response.raise_for_status()
                logger.info("payment_success", order_id=order_id, service="checkout-service")
            except httpx.TimeoutException:
                logger.error("payment_timeout", order_id=order_id, service="checkout-service")
                raise Exception("Payment service timeout")
            except httpx.HTTPStatusError as e:
                logger.error(
                    "payment_error",
                    order_id=order_id,
                    status_code=e.response.status_code,
                    service="checkout-service"
                )
                raise Exception(f"Payment service error: {e.response.status_code}")

# Failure simulation endpoints
@app.post("/simulate/failure/{failure_type}")
async def simulate_failure(failure_type: str):
    """Simulate various types of failures"""
    if failure_type == "payment_timeout":
        FAILURE_MODE["payment_timeout"] = True
        logger.warning("failure_mode_enabled", type="payment_timeout", service="checkout-service")
    elif failure_type == "inventory_unavailable":
        FAILURE_MODE["inventory_unavailable"] = True
        logger.warning("failure_mode_enabled", type="inventory_unavailable", service="checkout-service")
    elif failure_type == "high_latency":
        FAILURE_MODE["high_latency"] = True
        logger.warning("failure_mode_enabled", type="high_latency", service="checkout-service")
    else:
        raise HTTPException(status_code=400, detail="Unknown failure type")

    return {"status": "failure_mode_enabled", "type": failure_type}

@app.post("/simulate/recovery")
async def simulate_recovery():
    """Disable all failure modes"""
    FAILURE_MODE.update({k: False for k in FAILURE_MODE})
    logger.info("all_failure_modes_disabled", service="checkout-service")
    return {"status": "all_failure_modes_disabled"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)