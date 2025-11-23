"""
Transactions API endpoints.
"""
import logging
import uuid
from datetime import date
from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db
from app.models import Transaction

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=dict)
async def list_transactions(
    category: Optional[str] = Query(None, description="Filter by category"),
    date_from: Optional[date] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    date_to: Optional[date] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    min_amount: Optional[Decimal] = Query(None, description="Minimum amount"),
    max_amount: Optional[Decimal] = Query(None, description="Maximum amount"),
    status: Optional[str] = Query(None, description="Filter by status"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=500, description="Number of records to return"),
    db: Session = Depends(get_db),
) -> dict:
    """
    List transactions with optional filtering.

    Query parameters:
    - category: Filter by category name
    - date_from, date_to: Filter by date range
    - min_amount, max_amount: Filter by amount range
    - status: Filter by status (processed, needs_review)
    - skip, limit: Pagination
    """
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000000")

    transactions, total = crud.list_transactions(
        db,
        user_id=user_id,
        category=category,
        date_from=date_from,
        date_to=date_to,
        min_amount=min_amount,
        max_amount=max_amount,
        status=status,
        skip=skip,
        limit=limit,
    )

    # Convert to schema
    items = [schemas.TransactionOut.model_validate(t) for t in transactions]

    return {
        "items": items,
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.get("/{transaction_id}", response_model=schemas.TransactionDetailOut)
async def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
) -> schemas.TransactionDetailOut:
    """Get full transaction details including raw JSON."""
    transaction = crud.get_transaction(db, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    return schemas.TransactionDetailOut.model_validate(transaction)


@router.post("/{transaction_id}/override", response_model=schemas.OverrideOut)
async def override_transaction_category(
    transaction_id: int,
    request: schemas.TransactionOverrideRequest,
    db: Session = Depends(get_db),
) -> schemas.OverrideOut:
    """
    Override the category of a transaction.

    Creates an Override record and updates the transaction with the new category.
    Sets category_source to 'manual' and category_confidence to 1.0.
    """
    transaction = crud.get_transaction(db, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # Get old category before update
    old_category = transaction.category

    # Update transaction
    crud.update_transaction_category(
        db,
        transaction_id,
        category=request.category,
        confidence=1.0,
        source="manual",
        status="processed",
    )

    # Create override record
    override = crud.create_override(
        db,
        transaction_id=transaction_id,
        new_category=request.category,
        old_category=old_category,
        note=request.note,
        user_id=uuid.UUID("00000000-0000-0000-0000-000000000000"),
    )

    logger.info(
        f"Transaction {transaction_id} category overridden: "
        f"{old_category} -> {request.category}"
    )

    return schemas.OverrideOut.model_validate(override)
