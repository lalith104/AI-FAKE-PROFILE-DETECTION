
import math
import json
import joblib
import pandas as pd
import secrets
import hashlib

from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.explain import explain_profile
from app.gemini_service import generate_profile_analysis

from app.auth import (
    register_user,
    verify_otp,
    verify_password
)

from app.email_service import send_otp_email
from database.db import get_connection


# Project paths
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent

MODEL_PATH = PROJECT_ROOT / "models" / "best_model.pkl"
SCALER_PATH = PROJECT_ROOT / "models" / "scaler.pkl"

SESSION_DURATION_HOURS = 6
SESSION_COOKIE_NAME = "profileguard_session"


# FastAPI application
app = FastAPI(
    title="AI Fake Profile Detection API",
    description="API for detecting fake Instagram profiles using Machine Learning",
    version="1.0.0"
)


# Static files and HTML templates
app.mount(
    "/static",
    StaticFiles(directory=str(APP_DIR / "static")),
    name="static"
)

templates = Jinja2Templates(directory=str(APP_DIR / "templates"))


# Create a SHA-256 hash of the session token
def hash_session_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


# Get the currently logged-in user
def get_current_user(request: Request):

    token = request.cookies.get(SESSION_COOKIE_NAME)

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Please log in to continue."
        )

    token_hash = hash_session_token(token)

    connection = get_connection()

    try:
        session = connection.execute("""
            SELECT
                sessions.id AS session_id,
                sessions.expires_at,
                users.id AS user_id,
                users.full_name,
                users.email,
                users.is_verified
            FROM sessions
            JOIN users ON users.id = sessions.user_id
            WHERE sessions.token_hash = ?
        """, (token_hash,)).fetchone()

        if session is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid session. Please log in again."
            )

        expires_at = datetime.fromisoformat(session["expires_at"])

        if datetime.now(timezone.utc) >= expires_at:
            connection.execute(
                "DELETE FROM sessions WHERE id = ?",
                (session["session_id"],)
            )
            connection.commit()

            raise HTTPException(
                status_code=401,
                detail="Your session has expired. Please log in again."
            )

        if session["is_verified"] != 1:
            raise HTTPException(
                status_code=403,
                detail="Please verify your account first."
            )

        return {
            "id": session["user_id"],
            "full_name": session["full_name"],
            "email": session["email"]
        }

    finally:
        connection.close()


# User Registration API
@app.post("/register")
async def register(
    full_name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):

    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or not email or not password:
        raise HTTPException(
            status_code=400,
            detail="All fields are required."
        )

    if len(password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Password must contain at least 8 characters."
        )

    try:

        result = register_user(
            full_name,
            email,
            password
        )

        if not result["success"]:
            raise HTTPException(
                status_code=409,
                detail=result["message"]
            )

        user_id = result["user_id"]
        otp = result["otp"]
        is_new_user = result.get("is_new_user", True)

        try:
            await send_otp_email(email, otp)

        except Exception:

            # Delete only newly created accounts.
            # Preserve existing unverified accounts.
            if is_new_user:

                connection = get_connection()

                try:
                    connection.execute(
                        "DELETE FROM otp_challenges WHERE user_id = ?",
                        (user_id,)
                    )

                    connection.execute(
                        """
                        DELETE FROM users
                        WHERE id = ? AND is_verified = 0
                        """,
                        (user_id,)
                    )

                    connection.commit()

                finally:
                    connection.close()

            raise HTTPException(
                status_code=503,
                detail="Unable to send verification email. Please try again."
            )

        return {
            "success": True,
            "user_id": user_id,
            "message": result["message"]
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Registration failed due to an internal error."
        )


# OTP Verification API
@app.post("/verify-otp")
async def verify_user_otp(
    user_id: int = Form(...),
    otp: str = Form(...)
):

    if not otp.isdigit() or len(otp) != 6:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid 6-digit OTP."
        )

    try:
        result = verify_otp(user_id, otp)

        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )

        return result

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="OTP verification failed due to an internal error."
        )


# User Login API
@app.post("/login")
async def login(
    request: Request,
    identifier: str = Form(...),
    password: str = Form(...)
):

    email = identifier.strip().lower()

    if not email or not password:
        raise HTTPException(
            status_code=400,
            detail="Email and password are required."
        )

    connection = get_connection()

    try:
        user = connection.execute("""
            SELECT *
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

        if user is None or not verify_password(
            password,
            user["password_hash"]
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password."
            )

        if user["is_verified"] != 1:
            raise HTTPException(
                status_code=403,
                detail="Please verify your email before logging in."
            )

        # Remove expired sessions
        connection.execute(
            "DELETE FROM sessions WHERE expires_at <= ?",
            (datetime.now(timezone.utc).isoformat(),)
        )

        # Generate a secure random session token
        token = secrets.token_urlsafe(32)
        token_hash = hash_session_token(token)

        expires_at = (
            datetime.now(timezone.utc)
            + timedelta(hours=SESSION_DURATION_HOURS)
        ).isoformat()

        connection.execute("""
            INSERT INTO sessions (user_id, token_hash, expires_at)
            VALUES (?, ?, ?)
        """, (user["id"], token_hash, expires_at))

        connection.commit()

        response_data = {
            "success": True,
            "message": "Login successful.",
            "user": {
                "id": user["id"],
                "full_name": user["full_name"],
                "email": user["email"]
            },
            "expires_in": SESSION_DURATION_HOURS * 60 * 60
        }

    finally:
        connection.close()

    from fastapi.responses import JSONResponse

    response = JSONResponse(content=response_data)

    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=SESSION_DURATION_HOURS * 60 * 60,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        path="/"
    )

    return response


# Check current login session
@app.get("/me")
async def current_user(request: Request):

    user = get_current_user(request)

    return {
        "authenticated": True,
        "user": user
    }


# Logout API
@app.post("/logout")
async def logout(request: Request):

    token = request.cookies.get(SESSION_COOKIE_NAME)

    if token:
        token_hash = hash_session_token(token)

        connection = get_connection()

        try:
            connection.execute(
                "DELETE FROM sessions WHERE token_hash = ?",
                (token_hash,)
            )
            connection.commit()

        finally:
            connection.close()

    from fastapi.responses import JSONResponse

    response = JSONResponse({
        "success": True,
        "message": "Logged out successfully."
    })

    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax"
    )

    return response


# Homepage
@app.get("/")
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request}
    )


# Features required by the trained ML model
FEATURE_COLUMNS = [
    "profile pic",
    "nums/length username",
    "fullname words",
    "nums/length fullname",
    "name==username",
    "description length",
    "external URL",
    "private",
    "#posts",
    "#followers",
    "#follows"
]


BINARY_FIELDS = [
    "profile pic",
    "name==username",
    "external URL",
    "private"
]


RATIO_FIELDS = [
    "nums/length username",
    "nums/length fullname"
]


INTEGER_FIELDS = [
    "fullname words",
    "description length",
    "#posts",
    "#followers",
    "#follows"
]


# Validate submitted profile features
def validate_profile_data(profile_data):

    missing_fields = [
        field for field in FEATURE_COLUMNS
        if field not in profile_data
    ]

    if missing_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Missing fields: {missing_fields}"
        )

    extra_fields = [
        field for field in profile_data
        if field not in FEATURE_COLUMNS
    ]

    if extra_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Unexpected fields: {extra_fields}"
        )

    for field in FEATURE_COLUMNS:

        value = profile_data[field]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HTTPException(
                status_code=400,
                detail=f"{field} must be a number."
            )

        if not math.isfinite(value):
            raise HTTPException(
                status_code=400,
                detail=f"{field} must be a finite number."
            )

        if value < 0:
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be negative."
            )

    for field in BINARY_FIELDS:

        if profile_data[field] not in (0, 1):
            raise HTTPException(
                status_code=400,
                detail=f"{field} must be either 0 or 1."
            )

    for field in RATIO_FIELDS:

        if not 0 <= profile_data[field] <= 1:
            raise HTTPException(
                status_code=400,
                detail=f"{field} must be between 0 and 1."
            )

    for field in INTEGER_FIELDS:

        if not float(profile_data[field]).is_integer():
            raise HTTPException(
                status_code=400,
                detail=f"{field} must be a whole number."
            )


# Protected Prediction API
@app.post("/predict")
async def predict_profile(
    request: Request,
    profile_data: dict
):

    # Require a valid login session and identify the user
    current_user = get_current_user(request)

    try:
        validate_profile_data(profile_data)

        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)

        profile_df = pd.DataFrame(
            [[profile_data[field] for field in FEATURE_COLUMNS]],
            columns=FEATURE_COLUMNS
        )

        profile_scaled = scaler.transform(profile_df)

        # Random Forest prediction
        prediction = model.predict(profile_scaled)[0]

        class_index = list(model.classes_).index(prediction)

        confidence = (
            model.predict_proba(profile_scaled)[0][class_index] * 100
        )

        result = "Fake Profile" if prediction == 1 else "Real Profile"

        # SHAP explanation
        explanation = explain_profile(profile_data)

        # Generate Gemini AI analysis
        ai_analysis = None

        try:
            ai_analysis = generate_profile_analysis(
                prediction=result,
                confidence=round(float(confidence), 2),
                explanation=explanation
            )

        except Exception as e:
            print("Gemini AI analysis error:", str(e))

        # Save prediction history in SQLite
        connection = get_connection()

        try:
            connection.execute("""
                INSERT INTO prediction_history (
                    user_id,
                    prediction,
                    confidence,
                    profile_data,
                    explanation,
                    ai_analysis
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                current_user["id"],
                result,
                round(float(confidence), 2),
                json.dumps(profile_data),
                json.dumps(explanation),
                ai_analysis
            ))

            connection.commit()

        finally:
            connection.close()

        # Return prediction results to frontend
        return {
            "prediction": result,
            "confidence": round(float(confidence), 2),
            "explanation": explanation,
            "ai_analysis": ai_analysis,
            "ai_analysis_available": ai_analysis is not None
        }

    except HTTPException:
        raise

    except Exception as e:
        print("Prediction error:", str(e))

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while analyzing the profile."
        )


# Prediction History API
@app.get("/history")
async def get_prediction_history(request: Request):

    # Require login and identify the current user
    current_user = get_current_user(request)

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT
                id,
                prediction,
                confidence,
                profile_data,
                explanation,
                ai_analysis,
                created_at
            FROM prediction_history
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
            LIMIT 50
        """, (current_user["id"],)).fetchall()

        history = []

        for row in rows:
            history.append({
                "id": row["id"],
                "prediction": row["prediction"],
                "confidence": row["confidence"],
                "profile_data": json.loads(row["profile_data"]),
                "explanation": json.loads(row["explanation"]),
                "ai_analysis": row["ai_analysis"],
                "created_at": row["created_at"]
            })

        return {
            "success": True,
            "total": len(history),
            "history": history
        }

    finally:
        connection.close()
