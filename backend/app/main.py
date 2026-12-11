from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.requirement_routes import router as requirement_router
from app.api.sdlc_routes import router as sdlc_router


app = FastAPI(
    title="AI Enterprise SDLC Platform",
    version="1.0.0",
    description="Backend API for AI-Powered Enterprise SDLC Automation Platform"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(requirement_router)
app.include_router(sdlc_router)


@app.get("/")
def root():
    return {
        "message": "AI Enterprise SDLC Platform API is Running 🚀"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }