#!/bin/bash
# Migration script to create all database tables

set -e

echo "Running database migrations..."

# Create tables using SQLAlchemy
python -c "
from app.database import engine
from app.models import Base
from app.config import get_settings

settings = get_settings()
print(f'Connecting to: {settings.database_url.split(\"@\")[1] if \"@\" in settings.database_url else \"database\"}')

# Create all tables
Base.metadata.create_all(bind=engine)
print('✓ Database tables created')

# Seed categories
from app.database import SessionLocal
from app import crud

db = SessionLocal()
try:
    crud.seed_default_categories(db)
    print('✓ Default categories seeded')
finally:
    db.close()

print('✓ Migration complete!')
"

echo "Done!"
