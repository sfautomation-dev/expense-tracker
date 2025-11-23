"""
Celery tasks for async processing.
"""
import logging
import uuid
from pathlib import Path

from app.classifier import classify
from app.crud import (
    update_upload_job_status,
    create_transaction,
)
from app.database import SessionLocal
from app.schemas import TransactionCreate
from app.utils import stream_csv, normalize_row
from app.worker import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def process_upload(self, job_id: str, filepath: str) -> dict:
    """
    Process uploaded CSV file and categorize transactions.

    Args:
        job_id: UUID of the upload job
        filepath: Path to the uploaded CSV file

    Returns:
        Dictionary with processing statistics
    """
    db = SessionLocal()
    job_id_uuid = uuid.UUID(job_id)

    try:
        logger.info(f"Starting process_upload for job_id={job_id}, filepath={filepath}")

        # Update job status to processing
        update_upload_job_status(db, job_id_uuid, "processing")

        file_path = Path(filepath)
        if not file_path.exists():
            raise FileNotFoundError(f"CSV file not found: {filepath}")

        records_processed = 0
        records_failed = 0
        batch_size = 500
        batch = []

        # Stream CSV file
        for row_num, row in enumerate(stream_csv(filepath), start=1):
            try:
                # Normalize row
                normalized = normalize_row(row)

                # Classify transaction
                category, source, confidence = classify(
                    normalized["merchant"],
                    normalized["description"],
                )

                # Determine status based on classification confidence
                status = "processed" if category else "needs_review"

                # Create transaction schema
                transaction = TransactionCreate(
                    txn_date=normalized["txn_date"],
                    amount=normalized["amount"],
                    merchant=normalized["merchant"],
                    currency=normalized["currency"],
                    description=normalized["description"],
                    category=category,
                    category_confidence=confidence,
                    category_source=source,
                    status=status,
                    raw_json=normalized["raw_row"],
                )

                # Create transaction in DB
                create_transaction(
                    db,
                    transaction,
                    user_id=uuid.UUID("00000000-0000-0000-0000-000000000000"),
                    source_filename=file_path.name,
                )

                records_processed += 1

                # Batch commit for performance
                if row_num % batch_size == 0:
                    logger.info(f"Processed {row_num} rows so far...")

            except Exception as e:
                records_failed += 1
                logger.error(f"Error processing row {row_num}: {e}", exc_info=True)
                # Continue processing other rows

        # Final commit
        db.commit()

        logger.info(
            f"Completed process_upload: job_id={job_id}, "
            f"processed={records_processed}, failed={records_failed}"
        )

        # Update job status to done
        update_upload_job_status(
            db,
            job_id_uuid,
            "done",
            records_processed=records_processed,
            records_failed=records_failed,
        )

        return {
            "job_id": job_id,
            "records_processed": records_processed,
            "records_failed": records_failed,
            "status": "success",
        }

    except Exception as exc:
        logger.error(f"Error in process_upload: {exc}", exc_info=True)

        # Update job status to failed
        try:
            update_upload_job_status(
                db,
                job_id_uuid,
                "failed",
                error_message=str(exc),
            )
        except Exception as e:
            logger.error(f"Error updating job status to failed: {e}", exc_info=True)

        # Retry task with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))

    finally:
        db.close()
