from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from app.core.database import engine, Base
from app.routers import email_router, webhook_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")
    yield
    print("Shutting down...")

app = FastAPI(
    title="Email Service API",
    description="FastAPI email service with Nylas integration",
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

app.include_router(email_router.router, prefix="/api/v1/emails", tags=["Emails"])
app.include_router(webhook_router.router, prefix="/api/v1/webhooks", tags=["Webhooks"])

@app.get("/")
async def root():
    return {
        "message": "Email Service API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
