import asyncio
import json
import logging
import random
import time
from contextlib import asynccontextmanager
from typing import Optional

import structlog
from faker import Faker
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
class PaymentRequest(BaseModel):
    order_id: str
    amount: float
    payment_method: str

class PaymentResponse(BaseModel):
    transaction_id: str
    status: str
    order_id: str

# Global failure simulation
FAILURE_MODE = {
    "timeout": False,
    "throttling": False,
    "insufficient_funds": False,
    "card_declined": False
}

# Retry counter for throttling simulation
retry_count = 0

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    FastAPIInstrumentor.instrument_app(app)
    logger.info("payment_service_started", service="payment-service", port=8002)
    yield
    # Shutdown
    logger.info("payment_service_stopped", service="payment-service")

app = FastAPI(
    title="Payment Service",
    description="Demo payment service for GhostTrace",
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
        service="payment-service"
    )
    return response

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "payment-service"}

@app.post("/payment/process", response_model=PaymentResponse)
async def process_payment(request: PaymentRequest):
    global retry_count

    with tracer.start_as_current_span("process_payment") as span:
        transaction_id = f"txn_{request.order_id}"
        span.set_attribute("transaction.id", transaction_id)
        span.set_attribute("order.id", request.order_id)
        span.set_attribute("payment.amount", request.amount)
        span.set_attribute("payment.method", request.payment_method)

        logger.info(
            "payment_processing_started",
            transaction_id=transaction_id,
            order_id=request.order_id,
            amount=request.amount,
            payment_method=request.payment_method,
            service="payment-service"
        )

        # Simulate various failure modes
        if FAILURE_MODE["timeout"]:
            logger.warning("payment_timeout_simulated", transaction_id=transaction_id, service="payment-service")
            await asyncio.sleep(15)  # Longer than client timeout
            raise HTTPException(status_code=504, detail="Payment gateway timeout")

        if FAILURE_MODE["throttling"]:
            retry_count += 1
            if retry_count % 3 != 0:  # Fail 2 out of 3 attempts
                logger.error(
                    "dynamodb_throttling_simulated",
                    transaction_id=transaction_id,
                    retry_attempt=retry_count,
                    service="payment-service"
                )
                raise HTTPException(status_code=429, detail="DynamoDB throttling")

        if FAILURE_MODE["insufficient_funds"] and random.random() < 0.3:
            logger.error(
                "insufficient_funds",
                transaction_id=transaction_id,
                service="payment-service"
            )
            raise HTTPException(status_code=402, detail="Insufficient funds")

        if FAILURE_MODE["card_declined"] and random.random() < 0.2:
            logger.error(
                "card_declined",
                transaction_id=transaction_id,
                service="payment-service"
            )
            raise HTTPException(status_code=402, detail="Card declined")

        # Simulate processing time
        processing_time = random.uniform(0.1, 2.0)
        await asyncio.sleep(processing_time)

        # Simulate occasional random failures
        if random.random() < 0.05:  # 5% random failure rate
            logger.error(
                "payment_processing_failed",
                transaction_id=transaction_id,
                error="random_failure",
                service="payment-service"
            )
            raise HTTPException(status_code=500, detail="Payment processing failed")

        logger.info(
            "payment_processing_completed",
            transaction_id=transaction_id,
            processing_time=processing_time,
            service="payment-service"
        )

        return PaymentResponse(
            transaction_id=transaction_id,
            status="completed",
            order_id=request.order_id
        )

# Failure simulation endpoints
@app.post("/simulate/failure/{failure_type}")
async def simulate_failure(failure_type: str):
    """Simulate various types of payment failures"""
    if failure_type in FAILURE_MODE:
        FAILURE_MODE[failure_type] = True
        logger.warning("failure_mode_enabled", type=failure_type, service="payment-service")
        return {"status": "failure_mode_enabled", "type": failure_type}
    else:
        raise HTTPException(status_code=400, detail="Unknown failure type")

@app.post("/simulate/recovery")
async def simulate_recovery():
    """Disable all failure modes"""
    global retry_count
    FAILURE_MODE.update({k: False for k in FAILURE_MODE})
    retry_count = 0
    logger.info("all_failure_modes_disabled", service="payment-service")
    return {"status": "all_failure_modes_disabled"}

@app.get("/metrics")
async def get_metrics():
    """Return mock metrics for monitoring"""
    return {
        "service": "payment-service",
        "metrics": {
            "total_transactions": random.randint(1000, 5000),
            "success_rate": random.uniform(0.85, 0.99),
            "average_processing_time": random.uniform(0.5, 2.0),
            "error_rate": random.uniform(0.01, 0.15),
            "throttling_events": retry_count
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)