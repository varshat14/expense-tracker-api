"""Entrypoint for the Smart Expense Tracker API."""
from fastapi import FastAPI

from .routes import router

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A small REST API for tracking personal expenses.",
    version="1.0.0",
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "Smart Expense Tracker API",
        "docs": "/docs",
    }
