import sqlite3
import json
from datetime import datetime, timedelta

CACHE_DB = "bot_cache.db"


def init_db():
    conn = sqlite3.connect(CACHE_DB)
    cursor = conn.cursor()
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS api_cache
           (endpoint TEXT PRIMARY KEY, response TEXT, timestamp DATETIME)'''
    )
    conn.commit()
    conn.close()


def clean_old_cache():
    limit = datetime.now() - timedelta(hours=48)
    conn = sqlite3.connect(CACHE_DB)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM api_cache WHERE timestamp < ?", (limit,))
    conn.commit()
    conn.close()


def get_cached_data(endpoint):
    clean_old_cache()
    conn = sqlite3.connect(CACHE_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT response FROM api_cache WHERE endpoint = ?", (endpoint,))
    row = cursor.fetchone()
    conn.close()
    return json.loads(row[0]) if row else None


def save_to_cache(endpoint, data):
    conn = sqlite3.connect(CACHE_DB)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO api_cache VALUES (?, ?, ?)",
        (endpoint, json.dumps(data), datetime.now()),
    )
    conn.commit()
    conn.close()


init_db()