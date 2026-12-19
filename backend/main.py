from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.auth import router as auth_router
from routes.assessments import router as assessments_router
from routes.management import router as management_router

app = FastAPI(
    title="KidneyCare AI API",
    description="REST API for the KidneyCare AI academic prototype.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(assessments_router, prefix="/api/assessments", tags=["assessments"])
app.include_router(management_router, prefix="/api", tags=["management"])


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "model_status": "not_integrated"}
