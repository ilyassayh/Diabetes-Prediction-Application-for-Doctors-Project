import os
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "dbname": os.getenv("DB_NAME", "appdiab"),   # <- ensure this matches your real DB
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "port": os.getenv("DB_PORT", "5432"),
    "cursor_factory": RealDictCursor,            # <- key: dict-like rows
}

def get_db_connection():
    """Create a DB connection with RealDictCursor."""
    return psycopg2.connect(**DB_CONFIG)

@contextmanager
def get_cursor(commit: bool = False):
    """
    Context manager that yields a cursor and cleans up safely.
    Usage:
        with get_cursor() as cur:
            cur.execute("SELECT 1")
            row = cur.fetchone()
        # or for writes:
        with get_cursor(commit=True) as cur:
            cur.execute("INSERT ...", (...,))
    """
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
