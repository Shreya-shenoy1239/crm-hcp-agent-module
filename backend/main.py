from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models.database import Base, engine
from routers import interactions, chat
from seed import seed_database
import os

# Create DB tables
Base.metadata.create_all(bind=engine)

# Seed with sample data
try:
    seed_database()
except Exception as e:
    print(f"Seeding skipped: {e}")

app = FastAPI(
    title="AI-First CRM – HCP Module",
    description="LangGraph-powered CRM system for pharmaceutical field representatives",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(interactions.router, prefix="/api", tags=["CRM"])
app.include_router(chat.router, prefix="/api", tags=["AI Agent"])


@app.get("/")
def root():
    return {
        "message": "AI-First CRM HCP Module API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy", "agent": "LangGraph + Groq (llama-3.3-70b-versatile)"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
