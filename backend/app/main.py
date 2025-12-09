# FastAPI main application file
# This file initializes the FastAPI application and includes all route modules

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.routes import extraction, retrieval, scoring

# Initialize FastAPI application
app = FastAPI(
    title="CiteMe API",
    description="Automated citation and fact-checking API",
    version="1.0.0"
)

# Configure CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include route modules
app.include_router(extraction.router, prefix="/api/extraction", tags=["extraction"])
app.include_router(retrieval.router, prefix="/api/retrieval", tags=["retrieval"])
app.include_router(scoring.router, prefix="/api/scoring", tags=["scoring"])

@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {"message": "CiteMe API is running"}

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


