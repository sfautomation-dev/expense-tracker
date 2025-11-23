"""
Tests for API endpoints.
"""
import json
import tempfile
from pathlib import Path
from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import get_db
from app.models import Base


# Use SQLite for testing
@pytest.fixture(scope="function")
def test_db():
    """Create a test database."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestingSessionLocal()
    app.dependency_overrides.clear()


@pytest.fixture
def client(test_db):
    """Create test client."""
    return TestClient(app)


class TestHealth:
    """Test health check endpoint."""

    def test_health_check(self, client: TestClient) -> None:
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_root_endpoint(self, client: TestClient) -> None:
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "Welcome" in response.json()["message"]


class TestCategories:
    """Test categories endpoint."""

    def test_list_categories(self, client: TestClient) -> None:
        """Test listing categories."""
        response = client.get("/api/v1/categories")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # Should have default categories seeded
        assert len(data) > 0
        # Check for expected categories
        category_names = [c["name"] for c in data]
        assert "Food" in category_names or "Transport" in category_names


class TestUploads:
    """Test upload endpoints."""

    def test_upload_csv_file(self, client: TestClient) -> None:
        """Test uploading a CSV file."""
        # Create a simple CSV file
        csv_content = b"date,merchant,amount\n2024-01-15,Starbucks,5.50\n2024-01-16,Uber,18.75"
        
        response = client.post(
            "/api/v1/uploads",
            files={"file": ("test.csv", BytesIO(csv_content), "text/csv")},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_upload_non_csv_file(self, client: TestClient) -> None:
        """Test uploading non-CSV file fails."""
        response = client.post(
            "/api/v1/uploads",
            files={"file": ("test.txt", BytesIO(b"not csv"), "text/plain")},
        )
        
        assert response.status_code == 400
        assert "CSV" in response.json()["detail"]

    def test_upload_empty_file(self, client: TestClient) -> None:
        """Test uploading empty file fails."""
        response = client.post(
            "/api/v1/uploads",
            files={"file": ("test.csv", BytesIO(b""), "text/csv")},
        )
        
        assert response.status_code == 400
        assert "empty" in response.json()["detail"].lower()

    def test_get_upload_status(self, client: TestClient) -> None:
        """Test getting upload status."""
        # First upload a file
        csv_content = b"date,merchant,amount\n2024-01-15,Starbucks,5.50"
        upload_response = client.post(
            "/api/v1/uploads",
            files={"file": ("test.csv", BytesIO(csv_content), "text/csv")},
        )
        
        job_id = upload_response.json()["job_id"]
        
        # Get status
        response = client.get(f"/api/v1/uploads/{job_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == job_id
        assert data["status"] in ["pending", "processing", "done", "failed"]

    def test_get_upload_status_not_found(self, client: TestClient) -> None:
        """Test getting non-existent upload status."""
        import uuid
        fake_job_id = str(uuid.uuid4())
        
        response = client.get(f"/api/v1/uploads/{fake_job_id}")
        assert response.status_code == 404


class TestTransactions:
    """Test transaction endpoints."""

    def test_list_transactions_empty(self, client: TestClient) -> None:
        """Test listing transactions when empty."""
        response = client.get("/api/v1/transactions")
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0

    def test_list_transactions_with_pagination(self, client: TestClient) -> None:
        """Test listing transactions with pagination params."""
        response = client.get("/api/v1/transactions?skip=0&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "skip" in data
        assert "limit" in data

    def test_get_transaction_not_found(self, client: TestClient) -> None:
        """Test getting non-existent transaction."""
        response = client.get("/api/v1/transactions/999999")
        assert response.status_code == 404

    def test_list_transactions_with_filters(self, client: TestClient) -> None:
        """Test listing transactions with various filters."""
        # Test with various filters
        response = client.get(
            "/api/v1/transactions?category=Food&status=processed&min_amount=5&max_amount=100"
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert "items" in data
