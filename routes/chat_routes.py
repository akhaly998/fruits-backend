"""
=============================================================================
 Chat History Routes — Retrieve past analyses
=============================================================================
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import AnalysisHistory, get_db
from models import HistoryItem, HistoryResponse
from routes.dependencies import get_current_user_id

router = APIRouter(prefix="/history", tags=["History"])


@router.get("/", response_model=HistoryResponse)
def get_history(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """Get paginated analysis history for the authenticated user."""
    total = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.user_id == user_id)
        .count()
    )

    items = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.user_id == user_id)
        .order_by(AnalysisHistory.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return HistoryResponse(
        total=total,
        items=[HistoryItem.model_validate(item) for item in items],
    )


@router.delete("/{item_id}", status_code=204)
def delete_history_item(
    item_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """Delete a single history item."""
    item = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.id == item_id, AnalysisHistory.user_id == user_id)
        .first()
    )
    if item:
        db.delete(item)
        db.commit()
