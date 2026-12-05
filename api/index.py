"""
Vercel entry point for the RanchMind backend.

Vercel runs this file as a Python serverless function. Every request to
/api/... is sent here, and the real FastAPI app (ranchmind_backend/app/main.py)
is mounted under /api, so /api/health -> /health, /api/animals/ -> /animals/.
"""

import os
import sys

from fastapi import FastAPI

BACKEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ranchmind_backend")
sys.path.insert(0, BACKEND_DIR)

from app.main import app as ranchmind_app  # noqa: E402

app = FastAPI()
app.mount("/api", ranchmind_app)
