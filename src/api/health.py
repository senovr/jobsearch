"""
Health check endpoints for the Job Search Assistant API.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, Any

from src.db import get_db, test_connection, get_connection_info
from src.core.config import get_settings, validate_configuration
from src.models.pydantic_models import HealthCheck

router = APIRouter()


@router.get("/health", response_model=HealthCheck)
async def health_check():
    """Basic health check endpoint."""
    return HealthCheck(
        status="healthy",
        timestamp=datetime.now(),
        version=get_settings().app_version
    )


@router.get("/health/detailed")
async def detailed_health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Detailed health check with database and configuration status."""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now(),
        "version": get_settings().app_version,
        "checks": {}
    }
    
    # Database connectivity check
    try:
        db_connected = test_connection()
        health_status["checks"]["database"] = {
            "status": "healthy" if db_connected else "unhealthy",
            "connected": db_connected
        }
        
        if db_connected:
            conn_info = get_connection_info()
            health_status["checks"]["database"]["info"] = conn_info
    except Exception as e:
        health_status["checks"]["database"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Configuration check
    try:
        config_status = validate_configuration()
        health_status["checks"]["configuration"] = {
            "status": "healthy",
            "details": config_status
        }
    except Exception as e:
        health_status["checks"]["configuration"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "unhealthy"
    
    # Overall status
    if not health_status["checks"].get("database", {}).get("connected", False):
        health_status["status"] = "unhealthy"
    
    return health_status


@router.get("/health/ready")
async def readiness_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Readiness check for Kubernetes/Docker health checks."""
    try:
        # Test database connection
        if not test_connection():
            return {"status": "not_ready", "reason": "database_unavailable"}
        
        # Test basic database query
        db.execute("SELECT 1")
        
        return {"status": "ready"}
    except Exception as e:
        return {"status": "not_ready", "reason": str(e)}


@router.get("/health/live")
async def liveness_check() -> Dict[str, str]:
    """Liveness check for Kubernetes/Docker health checks."""
    return {"status": "alive"}
