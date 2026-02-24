# src/db.py
from sqlalchemy import create_engine
import logging

def get_db_engine(db_name='etl_database.db'):
    """Creates a connection to a local SQLite database."""
    try:
        engine = create_engine(f'sqlite:///{db_name}')
        logging.info("✅ Database connection established.")
        return engine
    except Exception as e:
        logging.error(f"❌ Database connection failed: {e}")
        return None
