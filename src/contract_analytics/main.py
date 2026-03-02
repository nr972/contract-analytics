"""FastAPI application entry point."""

import os
import signal
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from contract_analytics.api.v1 import analytics, contracts, playbook, reports
from contract_analytics.config import settings
from contract_analytics.database import Base, SessionLocal, engine

VALID_TERM_TYPES = {
    "liability_cap": [
        "absolute_cap",
        "percentage_cap",
    ],
    "indemnity": [
        "mutual_indemnity",
        "one_way_indemnity",
        "ip_indemnity",
        "carve_out",
    ],
    "payment_terms": [
        "net_days",
        "milestone",
    ],
    "warranty": [
        "warranty_period",
        "warranty_scope",
    ],
    "termination": [
        "for_cause",
        "for_convenience",
        "notice_period",
        "auto_renewal",
    ],
    "sla": [
        "uptime_sla",
        "response_time_sla",
        "sla_credits",
        "sla_remedy",
    ],
    "contract_value": [
        "total_value",
        "annual_value",
    ],
    "term_duration": [
        "initial_term",
        "renewal_term",
    ],
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables on startup."""
    # Import models so they are registered with Base
    import contract_analytics.models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    # Seed default playbook targets and sample contracts
    from contract_analytics.services.seed import (
        seed_default_targets,
        seed_sample_contracts,
    )

    db = SessionLocal()
    try:
        seed_default_targets(db)
        seed_sample_contracts(db)
    finally:
        db.close()

    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — permissive for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(contracts.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(playbook.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "app": settings.app_name}


@app.get("/api/v1/term-types")
def get_term_types():
    """Return the list of valid term types and subtypes."""
    return VALID_TERM_TYPES


@app.post("/api/v1/shutdown")
def shutdown():
    """Gracefully shut down the API and all related services.

    Sends SIGTERM to the process group after a short delay so the
    response can be returned first. The start.sh trap handles cleanup
    of both the API and frontend processes.
    """
    def _shutdown():
        try:
            # Signal the entire process group (start.sh + children)
            os.killpg(os.getpgrp(), signal.SIGTERM)
        except ProcessLookupError:
            # Fallback: just kill this process
            os.kill(os.getpid(), signal.SIGTERM)

    # Delay to allow the HTTP response to be sent
    threading.Timer(1.0, _shutdown).start()
    return {"status": "shutting_down"}
