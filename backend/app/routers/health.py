from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.config import settings
from app.dependencies import get_db

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health")
def health_check():
    """Simple endpoint used to confirm the API is running."""
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/health/db")
def database_health(db: Session = Depends(get_db)):
    """Confirms the database is reachable and lists the tables that exist."""
    try:
        db.execute(text("SELECT 1"))
        tables = sorted(inspect(db.get_bind()).get_table_names())
    except Exception:
        raise HTTPException(status_code=503, detail="Database is not reachable")

    return {
        "status": "ok",
        "database": db.get_bind().dialect.name,  # never expose the connection URL
        "table_count": len(tables),
        "tables": tables,
    }