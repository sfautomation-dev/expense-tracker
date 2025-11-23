# Expense Categorizer

A full-stack expense management and categorization application with a modern React frontend and production-ready FastAPI backend.

## Project Overview

**Expense Categorizer** is a web application that helps users upload, manage, and automatically categorize their expenses. It features:

- CSV file upload with async processing
- Automatic transaction categorization using rule-based and ML classification
- Transaction browsing with advanced filtering
- Manual category override functionality
- Dashboard with expense analytics
- Review page for transactions needing attention

## Full Stack Architecture

### Frontend

- **React 18** + **Vite** with modern JavaScript
- **React Router** for navigation
- **React Query** for server state management
- **TailwindCSS** for styling
- **react-hook-form** + **zod** for validation
- Responsive design with mobile support

### Backend

- **FastAPI**: RESTful API server
- **SQLAlchemy**: ORM for PostgreSQL
- **Celery**: Async task queue for background processing
- **Redis**: Celery broker and result backend
- **PostgreSQL**: Primary data store

### Services

- `frontend`: React app (port 3000)
- `web`: FastAPI backend (port 8000)
- `worker`: Celery worker for async jobs
- `db`: PostgreSQL database (port 5432)
- `redis`: Redis cache/broker (port 6379)

## Quick Start

### Prerequisites

- Docker & Docker Compose

### Start the Full Stack

```bash
docker compose up --build -d
```

This will start all services:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
  Wait for all services to be healthy:

```bash
docker compose ps
```

All services should show "healthy" or "running" status.

### Frontend Development (Local)

Run frontend separately from Docker for faster development:

```bash
cd frontend
npm install
npm run dev
```

Then update your `.env` to point to the backend:

```env
VITE_API_URL=http://localhost:8000
```

Frontend will be available at http://localhost:3000

### Backend Development (Local)

See [backend/README.md](backend/README.md) for local backend setup instructions.

## Usage

### Dashboard

View expense summary for the current month:

- Total expenses
- Transactions needing review
- Category breakdown chart

### Upload Page

Upload a CSV file with your expenses:

1. Click upload area or drag-and-drop
2. CSV must have columns: date, merchant, amount (at minimum)
3. Backend processes file asynchronously
4. Check upload status in real-time

Download sample CSV: [backend/app/sample_data/invoices_sample.csv](backend/app/sample_data/invoices_sample.csv)

### Transactions Page

Browse all transactions with filters:

- Filter by category, date range, amount
- Pagination support
- Click row to view details and override category

### Review Page

Transactions automatically categorized but with low confidence appear here.
Quick actions to accept or manually override suggestions.

## API Endpoints

All under `/api/v1`:

### Uploads

- `POST /uploads` - Upload CSV file
- `GET /uploads/{job_id}` - Check upload status

### Transactions

- `GET /transactions` - List with filters
- `GET /transactions/{id}` - Get details
- `POST /transactions/{id}/override` - Override category

### Categories

- `GET /categories` - List all categories

Full interactive docs at http://localhost:8000/docs

---

## Backend Documentation

# Expense Categorizer Backend

A production-ready backend for categorizing expenses using FastAPI, SQLAlchemy, Celery, and PostgreSQL. Includes async CSV ingestion and rule-based + ML classification.

## Architecture

- **FastAPI**: RESTful API server
- **SQLAlchemy**: ORM for PostgreSQL
- **Celery**: Async task queue for background processing
- **Redis**: Celery broker and result backend
- **PostgreSQL**: Primary data store
- **Docker Compose**: Local development stack

### Services

- `web`: FastAPI application (port 8000)
- `worker`: Celery worker for async CSV processing
- `db`: PostgreSQL database (port 5432)
- `redis`: Redis cache/broker (port 6379)

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)
- Poetry (for local development)

### 1. Start the Stack

```bash
docker compose up --build -d
```

This will:

- Build the backend image
- Start PostgreSQL, Redis, FastAPI web server, and Celery worker
- Create database tables automatically
- Seed default categories

Wait for all services to be healthy:

```bash
docker compose ps
```

### 2. Run Migrations (Optional - Automatic)

```bash
docker compose exec web sh -c "python -c \"from app.database import engine; from app.models import Base; from app.config import get_settings; Base.metadata.create_all(bind=engine); from app.database import SessionLocal; from app import crud; db = SessionLocal(); crud.seed_default_categories(db); db.close(); print('Migrated!')\""
```

Or manually:

```bash
docker compose exec web bash migrate.sh
```

### 3. View API Documentation

Open your browser to: http://localhost:8000/docs

You'll see the full interactive Swagger UI with all endpoints.

### 4. Upload a Sample CSV

#### Using curl

```bash
curl -X POST "http://localhost:8000/api/v1/uploads" \
  -F "file=@backend/app/sample_data/invoices_sample.csv"
```

Response:

```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

#### Check Upload Status

```bash
curl "http://localhost:8000/api/v1/uploads/123e4567-e89b-12d3-a456-426614174000"
```

Response:

```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "filename": "invoices_sample.csv",
  "status": "done",
  "records_processed": 20,
  "records_failed": 0,
  "error_message": null,
  "created_at": "2024-01-15T10:00:00",
  "started_at": "2024-01-15T10:00:01",
  "completed_at": "2024-01-15T10:00:05"
}
```

### 5. Query Transactions

#### List all transactions

```bash
curl "http://localhost:8000/api/v1/transactions"
```

#### Filter by category

```bash
curl "http://localhost:8000/api/v1/transactions?category=Food&limit=10"
```

#### Filter by date range

```bash
curl "http://localhost:8000/api/v1/transactions?date_from=2024-01-01&date_to=2024-01-31"
```

#### Filter by amount

```bash
curl "http://localhost:8000/api/v1/transactions?min_amount=10&max_amount=100"
```

#### Get transaction details

```bash
curl "http://localhost:8000/api/v1/transactions/1"
```

### 6. List Categories

```bash
curl "http://localhost:8000/api/v1/categories"
```

Response:

```json
[
  {"id": 1, "name": "Food", "description": "Dining, groceries, restaurants"},
  {"id": 2, "name": "Transport", "description": "Uber, taxi, fuel, public transit"},
  {"id": 3, "name": "Utilities", "description": "Electricity, water, gas, internet"},
  ...
]
```

### 7. Override Transaction Category

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/1/override" \
  -H "Content-Type: application/json" \
  -d '{
    "category": "Entertainment",
    "note": "Actually this was a movie, not a book"
  }'
```

## API Endpoints

### Uploads

- `POST /api/v1/uploads` - Upload CSV file for processing
- `GET /api/v1/uploads/{job_id}` - Get upload job status

### Transactions

- `GET /api/v1/transactions` - List transactions (with filtering & pagination)
  - Query params: `category`, `date_from`, `date_to`, `min_amount`, `max_amount`, `status`, `skip`, `limit`
- `GET /api/v1/transactions/{id}` - Get transaction details
- `POST /api/v1/transactions/{id}/override` - Override transaction category

### Categories

- `GET /api/v1/categories` - List all categories

### Health

- `GET /health` - Health check
- `GET /` - API info

## CSV Format

Expected CSV columns (case-insensitive, flexible field names):

```csv
date,merchant,amount,currency,description
2024-01-01,Starbucks,5.50,USD,Morning coffee
2024-01-02,Uber,18.75,USD,Ride to office
2024-01-03,Whole Foods,87.32,USD,Grocery shopping
```

Supported date formats:

- `2024-01-15` (ISO)
- `01/15/2024` (US)
- `15/01/2024` (EU)
- `2024/01/15`
- `01-15-2024`
- `15-01-2024`
- `20240115`

Supported amount formats:

- `100.50`
- `$100.50` (any currency symbol)
- `1,234.56` (thousands separators)
- `-50.25` (negative amounts)

Flexible column names:

- Date: `date`, `txn_date`, `transaction_date`
- Amount: `amount`, `valor`, `value`, `transaction amount`
- Merchant: `merchant`, `company`, `vendor`, `payee`
- Description: `description`, `detail`, `notes`, `memo`
- Currency: `currency`, `currency_code` (optional, defaults to USD)

## Classification System

### Rule-Based Classifier

The classifier uses regex pattern matching to categorize transactions based on merchant and description:

```python
# Examples of rules:
"uber|lyft|taxi|grab" -> "Transport"
"starbucks|cafe|coffee" -> "Food"
"amazon|ebay" -> "Shopping"
"netflix|spotify|hulu" -> "Entertainment"
"doctor|pharmacy|medical" -> "Healthcare"
```

### ML Classifier (Stub)

Currently a placeholder for ML-based classification. To enable:

1. Train a model on labeled transaction data
2. Save using joblib: `joblib.dump(model, "models/classifier.pkl")`
3. Implement in `app/classifier.py:classify_with_ml()`
4. Use TF-IDF + LogisticRegression (or similar)

### Classification Confidence

- **High Confidence (≥ 0.9)**: Rule-based match
- **Medium Confidence (0.5-0.9)**: ML-based prediction
- **Low Confidence (< 0.5)**: Status set to "needs_review"

## Local Development

### Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
poetry install

# Copy environment file
cp .env.example .env
```

### Run Tests

```bash
pytest app/tests/ -v
```

### Run Locally (Without Docker)

```bash
# Terminal 1: Start FastAPI
uvicorn app.main:app --reload

# Terminal 2: Start Celery worker
celery -A app.worker celery_app worker --loglevel=info

# Terminal 3: Redis (if not running)
redis-server
```

Requires PostgreSQL running. Update `.env` with local credentials.

## Environment Variables

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/expense_db

# Redis
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Application
SECRET_KEY=your-secret-key-here
DEBUG=False
LOG_LEVEL=INFO
```

See `.env.example` for complete list.

## Database Schema

### Transactions

```sql
CREATE TABLE transactions (
  id BIGINT PRIMARY KEY,
  user_id UUID NOT NULL,
  source_filename VARCHAR(255),
  txn_date DATE NOT NULL,
  amount NUMERIC(15,2) NOT NULL,
  currency VARCHAR(3) NOT NULL,
  merchant VARCHAR(255) NOT NULL,
  description TEXT,
  raw_json JSONB NOT NULL,
  category VARCHAR(100),
  category_confidence FLOAT,
  category_source VARCHAR(20),  -- 'rule', 'ml', 'manual'
  status VARCHAR(20),  -- 'processed', 'needs_review'
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL
);
```

### Upload Jobs

```sql
CREATE TABLE upload_jobs (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL,
  filename VARCHAR(255) NOT NULL,
  status VARCHAR(20) NOT NULL,  -- 'pending', 'processing', 'done', 'failed'
  error_message TEXT,
  records_processed INT DEFAULT 0,
  records_failed INT DEFAULT 0,
  created_at TIMESTAMP NOT NULL,
  started_at TIMESTAMP,
  completed_at TIMESTAMP
);
```

### Categories

```sql
CREATE TABLE categories (
  id INT PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL,
  description VARCHAR(500),
  created_at TIMESTAMP NOT NULL
);
```

### Overrides

```sql
CREATE TABLE overrides (
  id UUID PRIMARY KEY,
  transaction_id BIGINT NOT NULL REFERENCES transactions(id),
  user_id UUID NOT NULL,
  old_category VARCHAR(100),
  new_category VARCHAR(100) NOT NULL,
  note TEXT,
  created_at TIMESTAMP NOT NULL
);
```

## Monitoring

### View Logs

```bash
# Web service
docker compose logs web -f

# Worker
docker compose logs worker -f

# Database
docker compose logs db -f
```

### Access Database

```bash
docker compose exec db psql -U expense_user -d expense_db

# List tables
\dt

# Query transactions
SELECT id, merchant, category, amount FROM transactions LIMIT 10;
```

### Monitor Celery

The Celery worker logs are visible in:

```bash
docker compose logs worker -f
```

Each task logs:

- Start/completion time
- Rows processed
- Errors encountered

## Troubleshooting

### Container won't start

```bash
# Check logs
docker compose logs web

# Rebuild
docker compose down
docker compose up --build
```

### Database connection error

```bash
# Check if db is healthy
docker compose ps

# Check db logs
docker compose logs db
```

### Celery tasks not processing

```bash
# Check worker is running
docker compose ps worker

# Check worker logs
docker compose logs worker

# Verify Redis is running
docker compose exec redis redis-cli ping
```

### CSV not uploading

- Ensure file is valid CSV format
- Check file size (max 50MB)
- View logs: `docker compose logs web`
- Check /tmp/uploads in container exists

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app factory
│   ├── config.py               # Settings & environment config
│   ├── database.py             # SQLAlchemy setup
│   ├── models.py               # Database models
│   ├── schemas.py              # Pydantic schemas
│   ├── crud.py                 # Database operations
│   ├── classifier.py           # Classification logic
│   ├── utils.py                # Utilities (CSV parsing, normalization)
│   ├── worker.py               # Celery configuration
│   ├── tasks.py                # Async tasks
│   ├── api/
│   │   ├── __init__.py
│   │   ├── uploads.py          # Upload endpoints
│   │   ├── transactions.py     # Transaction endpoints
│   │   └── categories.py       # Category endpoints
│   ├── sample_data/
│   │   └── invoices_sample.csv # Sample CSV for testing
│   └── tests/
│       ├── __init__.py
│       ├── test_parser.py      # Parser tests
│       └── test_upload.py      # API tests
├── pyproject.toml              # Poetry dependencies
├── Dockerfile                  # Container image
├── .env.example                # Environment template
├── .gitignore
├── migrate.sh                  # Database migration script
└── README.md                   # This file

docker-compose.yml             # Local development stack
```

## Next Steps

### For Frontend Integration

The API is fully documented at `/docs`. Your frontend can:

1. **Upload files**: `POST /api/v1/uploads`
2. **Poll for status**: `GET /api/v1/uploads/{job_id}`
3. **List transactions**: `GET /api/v1/transactions` with filters
4. **Override categories**: `POST /api/v1/transactions/{id}/override`
5. **Get categories**: `GET /api/v1/categories`

### For Extending Classification

1. Collect labeled transaction data
2. Train a scikit-learn model
3. Save to `models/classifier.pkl`
4. Implement ML prediction in `app/classifier.py:classify_with_ml()`
5. Adjust confidence thresholds as needed

### For Production Deployment

- Use environment-specific `.env` files
- Enable HTTPS (reverse proxy like Nginx)
- Use managed database (RDS, CloudSQL)
- Use managed Redis (ElastiCache, Redis Cloud)
- Configure proper logging and monitoring
- Add authentication/authorization
- Run migrations with proper database migrations tool (Alembic)
- Scale workers based on load
- Add API rate limiting

## License

MIT

## Support

For issues or questions, check logs:

```bash
docker compose logs -f
```

Or examine specific service:

```bash
docker compose logs web -f
docker compose logs worker -f
```
