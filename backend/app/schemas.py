"""
Pydantic models for API request/response schemas.
"""
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class CategoryBase(BaseModel):
    """Base category schema."""

    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)


class CategoryCreate(CategoryBase):
    """Schema for creating a category."""

    pass


class CategoryOut(CategoryBase):
    """Schema for category output."""

    id: int

    class Config:
        from_attributes = True


class TransactionBase(BaseModel):
    """Base transaction schema."""

    merchant: str = Field(..., min_length=1, max_length=255)
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    description: Optional[str] = None
    txn_date: date


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction."""

    category: Optional[str] = None
    category_confidence: Optional[float] = None
    category_source: Optional[str] = None
    status: str = "processed"
    raw_json: dict


class TransactionOut(TransactionBase):
    """Schema for transaction output."""

    id: int
    user_id: uuid.UUID
    source_filename: Optional[str]
    category: Optional[str]
    category_confidence: Optional[float]
    category_source: Optional[str]
    status: str
    raw_json: dict
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TransactionDetailOut(TransactionOut):
    """Detailed transaction output with all fields."""

    pass


class TransactionOverrideRequest(BaseModel):
    """Request to override transaction category."""

    category: str = Field(..., min_length=1, max_length=100)
    note: Optional[str] = Field(None, max_length=500)


class OverrideOut(BaseModel):
    """Schema for override output."""

    id: uuid.UUID
    transaction_id: int
    old_category: Optional[str]
    new_category: str
    note: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class UploadJobResponse(BaseModel):
    """Response for file upload."""

    job_id: uuid.UUID


class UploadJobStatusOut(BaseModel):
    """Schema for upload job status."""

    id: uuid.UUID
    filename: str
    status: str
    records_processed: int
    records_failed: int
    error_message: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class TransactionFilterParams(BaseModel):
    """Query parameters for filtering transactions."""

    category: Optional[str] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    min_amount: Optional[Decimal] = None
    max_amount: Optional[Decimal] = None
    status: Optional[str] = None
    skip: int = Field(0, ge=0)
    limit: int = Field(50, ge=1, le=500)
