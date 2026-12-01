"""
Database configuration and connection management.
Automatically uses PostgreSQL (Supabase) when DATABASE_URL starts with
postgres:// or postgresql://, and falls back to SQLite for local development.
"""
import os
import re
import sqlite3
from contextlib import contextmanager

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./capstone.db")
IS_POSTGRES = DATABASE_URL.startswith("postgres://") or DATABASE_URL.startswith("postgresql://")

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "capstone.db")
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "db", "migrations", "001_initial_schema.sql")


class HybridRow(dict):
    """Row object supporting both dict-key access (row['col']) and positional index (row[0])."""

    def __init__(self, columns, values):
        super().__init__(zip(columns, values))
        self._values = tuple(values)

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._values[key]
        return super().__getitem__(key)


def _translate_sql_for_postgres(sql: str) -> str:
    """Translate SQLite idioms in route queries into PostgreSQL-compatible SQL."""
    # Replace ? placeholders with %s
    out = sql.replace("?", "%s")

    # Replace SQLite INSERT OR IGNORE INTO ... with PostgreSQL ON CONFLICT DO NOTHING
    if re.search(r"\bINSERT\s+OR\s+IGNORE\s+INTO\b", out, flags=re.IGNORECASE):
        out = re.sub(r"\bINSERT\s+OR\s+IGNORE\s+INTO\b", "INSERT INTO", out, flags=re.IGNORECASE)
        if "ON CONFLICT" not in out.upper():
            out = out.rstrip().rstrip(";") + " ON CONFLICT DO NOTHING"

    # Replace date('now', '-7 days') -> (CURRENT_DATE + INTERVAL '-7 days')::text
    out = re.sub(
        r"date\(\s*'now'\s*,\s*'([^']+)'\s*\)",
        lambda m: f"(CURRENT_DATE + INTERVAL '{m.group(1)}')::text",
        out,
        flags=re.IGNORECASE,
    )
    # Replace date('now', %s) -> (CURRENT_DATE + (%s)::interval)::text
    out = re.sub(
        r"date\(\s*'now'\s*,\s*%s\s*\)",
        "(CURRENT_DATE + (%s)::interval)::text",
        out,
        flags=re.IGNORECASE,
    )
    # Replace date('now') -> CURRENT_DATE::text
    out = re.sub(r"date\(\s*'now'\s*\)", "CURRENT_DATE::text", out, flags=re.IGNORECASE)

    return out


class PgCursorWrapper:
    """Cursor wrapper making psycopg2 behave like sqlite3.Cursor."""

    def __init__(self, pg_cursor):
        self._cur = pg_cursor

    def execute(self, sql: str, params=None):
        pg_sql = _translate_sql_for_postgres(sql)
        if params is not None:
            self._cur.execute(pg_sql, params)
        else:
            self._cur.execute(pg_sql)
        return self

    def fetchone(self):
        row = self._cur.fetchone()
        if row is None:
            return None
        cols = [d[0] for d in self._cur.description]
        return HybridRow(cols, row)

    def fetchall(self):
        rows = self._cur.fetchall()
        if not rows or not self._cur.description:
            return []
        cols = [d[0] for d in self._cur.description]
        return [HybridRow(cols, r) for r in rows]

    @property
    def rowcount(self):
        return self._cur.rowcount

    @property
    def lastrowid(self):
        return getattr(self._cur, "lastrowid", None)


class PgConnectionWrapper:
    """Connection wrapper making psycopg2 behave like sqlite3.Connection."""

    def __init__(self, pg_conn):
        self._conn = pg_conn

    def cursor(self):
        return PgCursorWrapper(self._conn.cursor())

    def execute(self, sql: str, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def executescript(self, script_sql: str):
        pg_script = script_sql.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
        with self._conn.cursor() as cur:
            cur.execute(pg_script)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def get_connection():
    """Get a new database connection (PostgreSQL/Supabase if configured, else SQLite)."""
    if IS_POSTGRES:
        import psycopg2
        dsn = DATABASE_URL
        if dsn.startswith("postgres://"):
            dsn = "postgresql://" + dsn[len("postgres://"):]
        if "sslmode=" not in dsn and ("supabase" in dsn or "pooler" in dsn):
            sep = "&" if "?" in dsn else "?"
            dsn = f"{dsn}{sep}sslmode=require"
        return PgConnectionWrapper(psycopg2.connect(dsn))

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def ensure_demo_user():
    """Ensure the default demo user exists with valid credentials and settings."""
    from backend.middleware.auth import hash_password
    from datetime import datetime, timezone

    DEMO_USER_ID = "00000000-0000-0000-0000-000000000001"
    DEMO_EMAIL = "demo@mindpulse.io"
    DEMO_PASS = "Password123!"

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE email = ?", (DEMO_EMAIL,))
        existing = cursor.fetchone()
        now = datetime.now(timezone.utc).isoformat()

        if existing:
            cursor.execute("UPDATE users SET full_name = 'Demo User' WHERE id = ? AND full_name = 'Shray Demo'", (existing[0],))
        else:
            pw_hash = hash_password(DEMO_PASS)
            cursor.execute(
                """
                INSERT INTO users (id, email, password_hash, full_name, age, gender, occupation, country_code, email_verified, is_active, created_at)
                VALUES (?, ?, ?, 'Demo User', 24, 'male', 'Software Engineer', 'IN', TRUE, TRUE, ?)
                """,
                (DEMO_USER_ID, DEMO_EMAIL, pw_hash, now),
            )
            cursor.execute(
                """
                INSERT OR IGNORE INTO user_preferences (user_id, wellness_goal, stress_sources, typical_bedtime, typical_wake_time, activity_level, theme, mood_reminder_time, notifications_enabled, language)
                VALUES (?, 'Stress Reduction', 'Work|Deadlines', '23:00', '07:30', 'moderate', 'dark', '09:00', TRUE, 'en')
                """,
                (DEMO_USER_ID,),
            )
            cursor.execute(
                """
                INSERT OR IGNORE INTO privacy_settings (user_id, wearable_access, ai_personalization, chat_data_retention_days, allow_anonymous_analytics)
                VALUES (?, TRUE, TRUE, 90, FALSE)
                """,
                (DEMO_USER_ID,),
            )
            print(f"[OK] Demo user ({DEMO_EMAIL}) created successfully.")

        # Seed initial entries if empty so dashboard is immediately ready
        cursor.execute("SELECT COUNT(*) FROM mood_entries WHERE user_id = ?", (DEMO_USER_ID,))
        if cursor.fetchone()[0] == 0:
            import uuid
            from datetime import date
            mood_id = str(uuid.uuid4())
            today_str = date.today().isoformat()
            cursor.execute(
                """
                INSERT INTO mood_entries (id, user_id, entry_date, mood_score, mood_label, emotions, activities, triggers, note, created_at)
                VALUES (?, ?, ?, 4, 'good', 'Calm|Focused', 'Work|Meditation', 'Productive morning', 'Feeling balanced and ready for the day.', ?)
                """,
                (mood_id, DEMO_USER_ID, today_str, now),
            )

        cursor.execute("SELECT COUNT(*) FROM stress_assessments WHERE user_id = ?", (DEMO_USER_ID,))
        if cursor.fetchone()[0] == 0:
            import uuid
            from datetime import date
            stress_id = str(uuid.uuid4())
            today_str = date.today().isoformat()
            cursor.execute(
                """
                INSERT INTO stress_assessments (id, user_id, assessment_date, q_stress, q_sleep_quality, q_energy, stress_score, stress_level, created_at)
                VALUES (?, ?, ?, 2, 4, 4, 38, 'moderate', ?)
                """,
                (stress_id, DEMO_USER_ID, today_str, now),
            )

        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"[WARNING] Could not ensure demo user: {e}")
    finally:
        conn.close()


def init_db():
    """Initialize the database with the schema and ensure default demo user."""
    conn = get_connection()
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
        target = "Supabase/PostgreSQL" if IS_POSTGRES else DB_PATH
        print(f"[OK] Database initialized at {target}")
    finally:
        conn.close()

    ensure_demo_user()


def seed_db():
    """Seed database from CSV files in the dataset directory."""
    import pandas as pd

    dataset_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dataset")
    if not os.path.exists(dataset_dir):
        print("[WARNING] No dataset directory found. Skipping seed.")
        return

    conn = get_connection()
    try:
        tables = [
            "users", "user_preferences", "privacy_settings", "emergency_contacts",
            "mood_entries", "stress_assessments", "sleep_records", "activity_records",
            "habit_definitions", "habit_logs", "wearable_devices", "wearable_data",
            "chat_sessions", "chat_messages", "notifications", "audit_logs",
            "predictions", "prediction_factors", "recommendations",
        ]
        for table in tables:
            csv_path = os.path.join(dataset_dir, f"{table}.csv")
            if not os.path.exists(csv_path):
                continue
            df = pd.read_csv(csv_path)
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            if count > 0:
                print(f"  {table}: already has {count:,} rows, skipping")
                continue
            if IS_POSTGRES:
                from sqlalchemy import create_engine
                dsn = DATABASE_URL.replace("postgres://", "postgresql://", 1)
                engine = create_engine(dsn)
                df.to_sql(table, engine, if_exists="append", index=False)
            else:
                df.to_sql(table, conn, if_exists="append", index=False)
            print(f"  {table}: seeded {len(df):,} rows")
        conn.commit()
        print("[OK] Database seeding complete!")
    finally:
        conn.close()
