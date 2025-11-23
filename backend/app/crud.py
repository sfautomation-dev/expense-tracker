"""
Database CRUD operations.
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import List, Optional, Tuple

from sqlalchemy import and_, desc
from sqlalchemy.orm import Session

from app import models, schemas


def seed_default_categories(db: Session) -> None:
    """Seed database with default expense categories if they don't exist."""
    default_categories = [
        ("Food", "Dining, groceries, restaurants"),
        ("Transport", "Uber, taxi, fuel, public transit"),
        ("Utilities", "Electricity, water, gas, internet"),
        ("Shopping", "Retail, online shopping"),
        ("Entertainment", "Movies, games, events"),
        ("Healthcare", "Medical, pharmacy, wellness"),
        ("Work", "Office supplies, professional services"),
        ("Other", "Miscellaneous expenses"),
    ]

    for name, description in default_categories:
        existing = db.query(models.Category).filter(models.Category.name == name).first()
        if not existing:
            category = models.Category(name=name, description=description)
            db.add(category)
    
    db.commit()


def get_category_by_name(db: Session, name: str) -> Optional[models.Category]:
    """Get category by name."""
    return db.query(models.Category).filter(models.Category.name == name).first()


def get_all_categories(db: Session) -> List[models.Category]:
    """Get all categories."""
    return db.query(models.Category).all()


def create_transaction(
    db: Session, transaction: schemas.TransactionCreate, user_id: uuid.UUID = None, source_filename: str = None
) -> models.Transaction:
    """Create a new transaction."""
    if user_id is None:
        user_id = uuid.UUID("00000000-0000-0000-0000-000000000000")

    db_transaction = models.Transaction(
        user_id=user_id,
        source_filename=source_filename,
        txn_date=transaction.txn_date,
        amount=transaction.amount,
        currency=transaction.currency,
        merchant=transaction.merchant,
        description=transaction.description,
        raw_json=transaction.raw_json,
        category=transaction.category,
        category_confidence=transaction.category_confidence,
        category_source=transaction.category_source,
        status=transaction.status,
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction


def get_transaction(db: Session, transaction_id: int) -> Optional[models.Transaction]:
    """Get transaction by ID."""
    return db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()


def list_transactions(
    db: Session,
    user_id: uuid.UUID = None,
    category: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    min_amount: Optional[Decimal] = None,
    max_amount: Optional[Decimal] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> Tuple[List[models.Transaction], int]:
    """
    List transactions with optional filters.
    Returns (transactions, total_count) tuple.
    """
    if user_id is None:
        user_id = uuid.UUID("00000000-0000-0000-0000-000000000000")

    query = db.query(models.Transaction).filter(models.Transaction.user_id == user_id)

    if category:
        query = query.filter(models.Transaction.category == category)
    if date_from:
        query = query.filter(models.Transaction.txn_date >= date_from)
    if date_to:
        query = query.filter(models.Transaction.txn_date <= date_to)
    if min_amount:
        query = query.filter(models.Transaction.amount >= min_amount)
    if max_amount:
        query = query.filter(models.Transaction.amount <= max_amount)
    if status:
        query = query.filter(models.Transaction.status == status)

    total_count = query.count()
    transactions = query.order_by(desc(models.Transaction.txn_date)).offset(skip).limit(limit).all()

    return transactions, total_count


def update_transaction_category(
    db: Session,
    transaction_id: int,
    category: str,
    confidence: float,
    source: str,
    status: str = "processed",
) -> Optional[models.Transaction]:
    """Update transaction category and related fields."""
    db_transaction = db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()
    if db_transaction:
        db_transaction.category = category
        db_transaction.category_confidence = confidence
        db_transaction.category_source = source
        db_transaction.status = status
        db.commit()
        db.refresh(db_transaction)
    return db_transaction


def create_upload_job(
    db: Session, filename: str, user_id: uuid.UUID = None
) -> models.UploadJob:
    """Create a new upload job."""
    if user_id is None:
        user_id = uuid.UUID("00000000-0000-0000-0000-000000000000")

    job = models.UploadJob(
        user_id=user_id,
        filename=filename,
        status="pending",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_upload_job(db: Session, job_id: uuid.UUID) -> Optional[models.UploadJob]:
    """Get upload job by ID."""
    return db.query(models.UploadJob).filter(models.UploadJob.id == job_id).first()


def update_upload_job_status(
    db: Session,
    job_id: uuid.UUID,
    status: str,
    error_message: Optional[str] = None,
    records_processed: int = 0,
    records_failed: int = 0,
) -> Optional[models.UploadJob]:
    """Update upload job status."""
    from datetime import datetime

    job = db.query(models.UploadJob).filter(models.UploadJob.id == job_id).first()
    if job:
        job.status = status
        if error_message:
            job.error_message = error_message
        if records_processed > 0:
            job.records_processed = records_processed
        if records_failed > 0:
            job.records_failed = records_failed
        if status == "processing" and not job.started_at:
            job.started_at = datetime.utcnow()
        if status in ["done", "failed"]:
            job.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(job)
    return job


def create_override(
    db: Session,
    transaction_id: int,
    new_category: str,
    user_id: uuid.UUID = None,
    old_category: Optional[str] = None,
    note: Optional[str] = None,
) -> models.Override:
    """Create a category override record."""
    if user_id is None:
        user_id = uuid.UUID("00000000-0000-0000-0000-000000000000")

    override = models.Override(
        transaction_id=transaction_id,
        user_id=user_id,
        old_category=old_category,
        new_category=new_category,
        note=note,
    )
    db.add(override)
    db.commit()
    db.refresh(override)
    return override


def get_transaction_overrides(db: Session, transaction_id: int) -> List[models.Override]:
    """Get all overrides for a transaction."""
    return (
        db.query(models.Override)
        .filter(models.Override.transaction_id == transaction_id)
        .order_by(desc(models.Override.created_at))
        .all()
    )
