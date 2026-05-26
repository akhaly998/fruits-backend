"""
=============================================================================
 Mobile API Routes — Simplified endpoints for Flutter app
 Provides /login and /check-fruit with the exact response format
 expected by the mobile client.
=============================================================================
"""

import io
from sqlalchemy.exc import SQLAlchemyError

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from PIL import Image
from sqlalchemy.orm import Session

from auth import create_access_token, verify_password
from database import AnalysisHistory, User, get_db
from core.analyzer import analyze
from core.parser import parse_freshness_response
from core.pricing import calculate_price
from routes.dependencies import get_current_user_id

from pydantic import BaseModel


# ── Pydantic schemas for mobile responses ────────────────────────────────────

class MobileLoginRequest(BaseModel):
    username: str
    password: str


class MobileLoginResponse(BaseModel):
    token: str
    user_id: str
    name: str


class MobileCheckFruitResponse(BaseModel):
    fruit: str
    quality: str
    confidence: float
    checked_by: str


# ── Router ───────────────────────────────────────────────────────────────────

router = APIRouter(tags=["Mobile API"])


@router.post("/login", response_model=MobileLoginResponse)
def mobile_login(req: MobileLoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate a user and return a JWT token.

    **Request body (JSON):**
    ```json
    { "username": "user123", "password": "mypassword" }
    ```

    **Response (JSON):**
    ```json
    { "token": "abc123xyz", "user_id": "1", "name": "John" }
    ```

    Use the returned `token` as a Bearer token in subsequent requests:
    `Authorization: Bearer <token>`
    """
    try:
        user = db.query(User).filter(User.username == req.username).first()
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error. Please try again.",
        )

    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(
        data={"sub": str(user.id), "username": user.username}
    )

    return MobileLoginResponse(
        token=token,
        user_id=str(user.id),
        name=user.username,
    )


@router.post("/check-fruit", response_model=MobileCheckFruitResponse)
async def check_fruit(
    image: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """
    Upload a fruit image for freshness analysis.

    **Headers:**
    `Authorization: Bearer <token>`

    **Body:** `multipart/form-data` with field `image` (the fruit photo)

    **Response (JSON):**
    ```json
    {
      "fruit": "apple",
      "quality": "good",
      "confidence": 0.95,
      "checked_by": "John"
    }
    ```

    Returns `401 Unauthorized` if the token is missing or invalid.
    """
    # ── Validate image ──────────────────────────────────────────────────────
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    try:
        contents = await image.read()
        pil_image = Image.open(io.BytesIO(contents)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read image file")

    # ── Look up the user's name ─────────────────────────────────────────────
    try:
        user = db.query(User).filter(User.id == user_id).first()
    except SQLAlchemyError:
        user = None
    checked_by = user.username if user else "Unknown"

    # ── Run AI analysis ─────────────────────────────────────────────────────
    try:
        inference = analyze(pil_image)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Model inference failed unexpectedly. Please try again.",
        )

    raw_response = inference["raw_response"]
    latency_ms = inference["latency_ms"]

    # ── Parse AI response ───────────────────────────────────────────────────
    parsed = parse_freshness_response(raw_response)

    # ── Calculate pricing ───────────────────────────────────────────────────
    pricing = calculate_price(
        produce_type=parsed["produce_type"],
        freshness_grade=parsed["freshness_grade"],
        freshness_score=parsed["freshness_score"],
    )

    # ── Map freshness grade → simple quality label ──────────────────────────
    quality_map = {
        "Prime": "fresh",
        "Mature": "good",
        "Near Expiry": "fair",
        "Spoiled": "bad",
    }
    quality = quality_map.get(parsed["freshness_grade"], "unknown")

    # ── Save to database ────────────────────────────────────────────────────
    history = AnalysisHistory(
        user_id=user_id,
        image_filename=image.filename or "upload.jpg",
        produce_type=parsed["produce_type"],
        freshness_grade=parsed["freshness_grade"],
        freshness_score=parsed["freshness_score"],
        confidence=parsed["confidence"],
        base_price=pricing["base_price"],
        final_price=pricing["final_price"],
        discount_percent=pricing["discount_percent"],
        action=pricing["action"],
        color_description=parsed["color_description"],
        texture_description=parsed["texture_description"],
        defects_found=parsed["defects_found"],
        reasoning=parsed["reasoning"],
        latency_ms=latency_ms,
    )
    try:
        db.add(history)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to save analysis result.",
        )

    # ── Return simplified mobile response ───────────────────────────────────
    return MobileCheckFruitResponse(
        fruit=parsed["produce_type"],
        quality=quality,
        confidence=round(parsed["confidence"], 2),
        checked_by=checked_by,
    )
