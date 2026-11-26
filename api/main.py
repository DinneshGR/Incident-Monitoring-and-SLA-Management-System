
from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from database.connection import engine
from api.routes import router


app = FastAPI(
    title="Application Incident Monitoring API",
    description="Incident, SLA and RCA management REST API",
    version="1.0.0"
)


app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "Application Incident Monitoring API",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health")
def health_check():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(error)
            }
        )
