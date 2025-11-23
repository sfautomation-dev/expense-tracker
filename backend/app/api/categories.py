"""
Categories API endpoints.
"""
import logging
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=List[schemas.CategoryOut])
async def list_categories(
    db: Session = Depends(get_db),
) -> List[schemas.CategoryOut]:
    """
    Get list of all available expense categories.

    Returns all categories seeded in the database.
    """
    categories = crud.get_all_categories(db)
    return [schemas.CategoryOut.model_validate(c) for c in categories]
