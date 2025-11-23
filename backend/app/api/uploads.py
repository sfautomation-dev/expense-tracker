"""
Upload API endpoints.
"""
import logging
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import UploadJobResponse, UploadJobStatusOut
from app.tasks import process_upload

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/uploads", tags=["uploads"])

UPLOAD_DIR = Path("/tmp/uploads")
UPLOAD_DIR.mkdir(exist_ok=True, parents=True)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


@router.post("", response_model=UploadJobResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> UploadJobResponse:
    """
    Upload a CSV file for processing.

    - Accepts multipart/form-data with "file" parameter
    - Stores file temporarily in container
    - Creates UploadJob record
    - Enqueues Celery task for async processing
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    # Read file content to check size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File size exceeds {MAX_FILE_SIZE / 1024 / 1024:.0f}MB limit",
        )

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="File is empty")

    try:
        # Generate unique filename
        unique_filename = f"{uuid.uuid4()}_{file.filename}"
        filepath = UPLOAD_DIR / unique_filename

        # Save file
        with open(filepath, "wb") as f:
            f.write(content)

        logger.info(f"File saved: {filepath}")

        # Create upload job
        job = crud.create_upload_job(
            db,
            filename=file.filename,
            user_id=uuid.UUID("00000000-0000-0000-0000-000000000000"),
        )

        logger.info(f"Upload job created: {job.id}")

        # Enqueue Celery task
        task = process_upload.delay(str(job.id), str(filepath))
        logger.info(f"Celery task enqueued: {task.id}")

        return UploadJobResponse(job_id=job.id)

    except Exception as e:
        logger.error(f"Error uploading file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error processing upload")


@router.get("/{job_id}", response_model=UploadJobStatusOut)
async def get_upload_status(
    job_id: str,
    db: Session = Depends(get_db),
) -> UploadJobStatusOut:
    """
    Get the status of an upload job.

    Returns job details including processing status and record counts.
    """
    try:
        job_id_uuid = uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid job_id format")

    job = crud.get_upload_job(db, job_id_uuid)
    if not job:
        raise HTTPException(status_code=404, detail="Upload job not found")

    return UploadJobStatusOut.model_validate(job)
