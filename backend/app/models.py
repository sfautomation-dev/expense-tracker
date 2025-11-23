"""
SQLAlchemy ORM models.
"""
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Column, String, Integer, DateTime, Date, Numeric, Text, Float, ForeignKey, JSON, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Category(Base):
    """Expense category model."""

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    transactions = relationship("Transaction", back_populates="category_obj")

    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name={self.name})>"


class Transaction(Base):
    """Transaction/expense model."""

    __tablename__ = "transactions"

    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), default=uuid.UUID("00000000-0000-0000-0000-000000000000"), nullable=False, index=True)
    source_filename = Column(String(255), nullable=True)
    txn_date = Column(Date, nullable=False, index=True)
    amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), default="USD", nullable=False)
    merchant = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    raw_json = Column(JSON, nullable=False)
    category = Column(String(100), nullable=True, index=True)
    category_confidence = Column(Float, nullable=True)
    category_source = Column(String(20), nullable=True)  # 'rule', 'ml', 'manual'
    status = Column(String(20), default="processed", nullable=False, index=True)  # 'processed', 'needs_review'
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Foreign key
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)

    # Relationships
    category_obj = relationship("Category", back_populates="transactions")
    overrides = relationship("Override", back_populates="transaction")

    def __repr__(self) -> str:
        return f"<Transaction(id={self.id}, merchant={self.merchant}, amount={self.amount})>"


class UploadJob(Base):
    """Track file upload jobs."""

    __tablename__ = "upload_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), default=uuid.UUID("00000000-0000-0000-0000-000000000000"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    status = Column(String(20), default="pending", nullable=False, index=True)  # 'pending', 'processing', 'done', 'failed'
    error_message = Column(Text, nullable=True)
    records_processed = Column(Integer, default=0)
    records_failed = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return f"<UploadJob(id={self.id}, filename={self.filename}, status={self.status})>"


class Override(Base):
    """Track manual category overrides."""

    __tablename__ = "overrides"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    transaction_id = Column(BigInteger, ForeignKey("transactions.id"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), default=uuid.UUID("00000000-0000-0000-0000-000000000000"), nullable=False, index=True)
    old_category = Column(String(100), nullable=True)
    new_category = Column(String(100), nullable=False)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    transaction = relationship("Transaction", back_populates="overrides")

    def __repr__(self) -> str:
        return f"<Override(id={self.id}, transaction_id={self.transaction_id}, new_category={self.new_category})>"
