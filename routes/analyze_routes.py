"""
=============================================================================
 Analyze Routes — Image analysis endpoint
=============================================================================
"""

import io
from sqlalchemy.exc import SQLAlchemyError

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from PIL import Image
from sqlalchemy.orm import Session

from auth import decode_access_token
from database import AnalysisHistory, get_db
from models import AnalysisResponse, FreshnessResult, PricingResult
from core.analyzer import analyze
from core.parser import parse_freshness_response
from core.pricing import calculate_price
from routes.dependencies import get_current_user_id

router = APIRouter(prefix="/analyze", tags=["Analysis"])


@router.post("/", response_model=AnalysisResponse)
async def analyze_image(
    image: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """
    Upload a produce image and receive freshness analysis + dynamic pricing.
    Requires JWT authentication.
    """
    # Validate file type
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    try:
        contents = await image.read()
        pil_image = Image.open(io.BytesIO(contents)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read image file")

    # Step 1: Analyze via OpenAI Vision API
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

    # Step 2: Parse response
    parsed = parse_freshness_response(raw_response)

    # Step 3: Calculate pricing
    pricing = calculate_price(
        produce_type=parsed["produce_type"],
        freshness_grade=parsed["freshness_grade"],
        freshness_score=parsed["freshness_score"],
    )

    # Step 4: Save to history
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
            detail="Failed to save analysis history.",
        )

    return AnalysisResponse(
        freshness=FreshnessResult(**{
            k: parsed[k] for k in FreshnessResult.model_fields
        }),
        pricing=PricingResult(**{
            k: pricing[k] for k in PricingResult.model_fields
        }),
        latency_ms=latency_ms,
    )
