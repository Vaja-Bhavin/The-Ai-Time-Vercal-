
"""Initialize the database."""

import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import app
from database import db
from models.article import Article
from models.user import User

with app.app_context():
    db.create_all()
    print("Database tables created successfully!")
