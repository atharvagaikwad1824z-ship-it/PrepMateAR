from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import (
    auth,
    health,
    users,
    interviews,
    answers,
    evaluations,
    performance,
    recommendations,
    analytics,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the server starts: create any missing tables
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="PrepMate – Intelligent Mock Interview and Performance Evaluation System",
    lifespan=lifespan,
)

# Allow the React dev server to call this API from the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(interviews.router)
app.include_router(answers.router)
app.include_router(evaluations.router)
app.include_router(performance.router)
app.include_router(recommendations.router)
app.include_router(analytics.router)
@app.get("/")
def root():
    return {"message": "Welcome to the PrepMate API. Visit /docs for API documentation."}