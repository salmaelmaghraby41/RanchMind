import uuid

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from .database import Base, engine, get_db
from . import models
from .routers import alerts, animals, farm_routes


# =========================================================
# إنشاء جداول قاعدة البيانات
# =========================================================

Base.metadata.create_all(bind=engine)


# =========================================================
# إنشاء تطبيق FastAPI
# =========================================================

app = FastAPI(
    title="RanchMind API",
    description="Smart Farm Management System API",
    version="1.0.0"
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# Routers
# =========================================================

app.include_router(animals.router)
app.include_router(farm_routes.router)
app.include_router(alerts.router)


# =========================================================
# Google Client ID
# =========================================================

GOOGLE_CLIENT_ID = (
    "961137617824-62a73hl2cnpc3ocgoqunhhh5s32r1fps"
    ".apps.googleusercontent.com"
)


# =========================================================
# Google Login Request
# =========================================================

class GoogleLoginRequest(BaseModel):
    credential: str


# =========================================================
# Root Endpoint
# =========================================================

@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "RanchMind backend is running!"
    }


# =========================================================
# Health Check
# =========================================================

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "RanchMind API is running"
    }


# =========================================================
# Google Login
# =========================================================

@app.post("/auth/google")
def google_login(
    payload: GoogleLoginRequest,
    db: Session = Depends(get_db)
):
    try:

        # التحقق من Google Token
        idinfo = id_token.verify_oauth2_token(
            payload.credential,
            google_requests.Request(),
            GOOGLE_CLIENT_ID,
        )

        # بيانات المستخدم من Google
        email = idinfo.get("email")

        name = idinfo.get("name")

        if not name and email:
            name = email.split("@")[0]

        if not name:
            name = "Google User"

        picture = idinfo.get("picture")

        # التأكد من وجود Email
        if not email:
            raise HTTPException(
                status_code=400,
                detail="Google account email not found"
            )

        # البحث عن المستخدم
        user = (
            db.query(models.User)
            .filter(models.User.Username == email)
            .first()
        )

        # إذا المستخدم غير موجود → إنشاء مستخدم جديد
        if not user:

            user = models.User(
                Name=name,
                Role="Worker",
                Username=email,
                Password=str(uuid.uuid4()),
            )

            db.add(user)
            db.commit()
            db.refresh(user)

        # إرجاع بيانات المستخدم
        return {
            "success": True,
            "User_ID": user.User_ID,
            "Name": user.Name,
            "Role": user.Role,
            "Username": user.Username,
            "picture": picture,
        }

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid Google token"
        )

    except HTTPException:
        raise

    except Exception as e:
        print("Google Login Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Google login failed"
        )