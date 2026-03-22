import psycopg
from db_config import DB_CONFIG


def get_connection():
    return psycopg.connect(**DB_CONFIG)

from contextlib import contextmanager
import psycopg
from db_config import DB_CONFIG


def get_connection():
    return psycopg.connect(**DB_CONFIG)


@contextmanager
def get_cursor():
    conn = psycopg.connect(**DB_CONFIG)
    cur = conn.cursor()
    try:
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()