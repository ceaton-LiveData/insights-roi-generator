"""
Database connection and session management for Supabase Postgres.
Handles usage logging for chat, pitch, and calculate endpoints.
Logging runs in background threads to avoid blocking API responses.
"""

import os
from contextlib import contextmanager
from typing import Optional
import json
import threading
from queue import Queue, Empty
import atexit

from dotenv import load_dotenv

load_dotenv()

# Database URL from Supabase
DATABASE_URL = os.getenv("DATABASE_URL")

# Global connection pool
_pool = None
_pool_lock = threading.Lock()

# Background logging queue and thread
_log_queue = Queue()
_log_thread = None
_shutdown = False


def get_pool():
    """Get or create the connection pool (thread-safe)."""
    global _pool
    if _pool is None and DATABASE_URL:
        with _pool_lock:
            # Double-check after acquiring lock
            if _pool is None:
                try:
                    import psycopg_pool
                    _pool = psycopg_pool.ConnectionPool(
                        DATABASE_URL,
                        min_size=1,
                        max_size=5,
                        timeout=10,
                        open=False  # Don't open connections immediately
                    )
                    _pool.open()  # Open the pool
                except Exception as e:
                    print(f"Warning: Could not create database pool: {e}")
                    return None
    return _pool


@contextmanager
def get_connection():
    """Get a database connection from the pool."""
    pool = get_pool()
    if pool is None:
        yield None
        return

    try:
        conn = pool.getconn(timeout=5)
    except Exception as e:
        print(f"Warning: Could not get connection: {e}")
        yield None
        return

    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Warning: Database error: {e}")
    finally:
        try:
            pool.putconn(conn)
        except Exception:
            pass


def _log_worker():
    """Background worker that processes log entries from the queue."""
    global _shutdown
    while not _shutdown:
        try:
            # Wait for a log entry with timeout
            entry = _log_queue.get(timeout=1)
            if entry is None:  # Shutdown signal
                break

            log_type, args = entry
            try:
                if log_type == "session":
                    _do_log_session(*args)
                elif log_type == "chat":
                    _do_log_chat(*args)
                elif log_type == "pitch":
                    _do_log_pitch(*args)
                elif log_type == "calculate":
                    _do_log_calculate(*args)
                elif log_type == "endpoint":
                    _do_log_endpoint(*args)
            except Exception as e:
                print(f"Warning: Background log failed: {e}")

            _log_queue.task_done()
        except Empty:
            continue
        except Exception as e:
            print(f"Warning: Log worker error: {e}")


def _start_log_thread():
    """Start the background logging thread if not already running."""
    global _log_thread
    if _log_thread is None or not _log_thread.is_alive():
        _log_thread = threading.Thread(target=_log_worker, daemon=True)
        _log_thread.start()


def _shutdown_log_thread():
    """Shutdown the logging thread gracefully."""
    global _shutdown
    _shutdown = True
    _log_queue.put(None)  # Signal to stop
    if _log_thread and _log_thread.is_alive():
        _log_thread.join(timeout=2)


# Register shutdown handler
atexit.register(_shutdown_log_thread)


def init_database():
    """Initialize database tables if they don't exist."""
    if not DATABASE_URL:
        print("Warning: DATABASE_URL not set. Usage logging disabled.")
        return False

    try:
        with get_connection() as conn:
            if conn is None:
                return False

            with conn.cursor() as cur:
                # Sessions table - tracks browser sessions
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS sessions (
                        id SERIAL PRIMARY KEY,
                        session_id VARCHAR(64) UNIQUE NOT NULL,
                        user_name VARCHAR(255),
                        started_at TIMESTAMP DEFAULT NOW(),
                        last_active TIMESTAMP DEFAULT NOW(),
                        user_agent TEXT,
                        metadata JSONB DEFAULT '{}'
                    )
                """)

                # Usage logs - general endpoint tracking
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS usage_logs (
                        id SERIAL PRIMARY KEY,
                        timestamp TIMESTAMP DEFAULT NOW(),
                        session_id VARCHAR(64),
                        endpoint VARCHAR(50) NOT NULL,
                        request_summary JSONB,
                        response_time_ms INTEGER,
                        success BOOLEAN DEFAULT TRUE,
                        error_message TEXT
                    )
                """)

                # Chat messages - detailed chat tracking
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS chat_messages (
                        id SERIAL PRIMARY KEY,
                        timestamp TIMESTAMP DEFAULT NOW(),
                        session_id VARCHAR(64),
                        user_message TEXT NOT NULL,
                        agent_response TEXT,
                        tools_used TEXT[],
                        response_time_ms INTEGER,
                        token_usage JSONB,
                        facility_profile JSONB
                    )
                """)

                # Pitch requests - pitch generation tracking
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS pitch_requests (
                        id SERIAL PRIMARY KEY,
                        timestamp TIMESTAMP DEFAULT NOW(),
                        session_id VARCHAR(64),
                        audience VARCHAR(50) NOT NULL,
                        facility_profile JSONB,
                        tools_used TEXT[],
                        response_time_ms INTEGER,
                        token_usage JSONB
                    )
                """)

                # Calculate requests - ROI calculation tracking
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS calculate_requests (
                        id SERIAL PRIMARY KEY,
                        timestamp TIMESTAMP DEFAULT NOW(),
                        session_id VARCHAR(64),
                        inputs JSONB NOT NULL,
                        results_summary JSONB,
                        response_time_ms INTEGER
                    )
                """)

                # Create indexes for common queries
                cur.execute("""
                    CREATE INDEX IF NOT EXISTS idx_sessions_session_id ON sessions(session_id);
                    CREATE INDEX IF NOT EXISTS idx_usage_logs_session_id ON usage_logs(session_id);
                    CREATE INDEX IF NOT EXISTS idx_usage_logs_timestamp ON usage_logs(timestamp);
                    CREATE INDEX IF NOT EXISTS idx_chat_messages_session_id ON chat_messages(session_id);
                    CREATE INDEX IF NOT EXISTS idx_chat_messages_timestamp ON chat_messages(timestamp);
                    CREATE INDEX IF NOT EXISTS idx_pitch_requests_timestamp ON pitch_requests(timestamp);
                    CREATE INDEX IF NOT EXISTS idx_calculate_requests_timestamp ON calculate_requests(timestamp);
                """)

            conn.commit()

        # Start the background logging thread
        _start_log_thread()

        print("Database initialized successfully.")
        return True
    except Exception as e:
        print(f"Error initializing database: {e}")
        return False


# Internal functions that do the actual logging (run in background thread)

def _do_log_session(session_id: str, user_name: Optional[str], user_agent: Optional[str]):
    """Actually log session (called from background thread)."""
    with get_connection() as conn:
        if conn is None:
            return
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO sessions (session_id, user_name, user_agent, last_active)
                VALUES (%s, %s, %s, NOW())
                ON CONFLICT (session_id)
                DO UPDATE SET last_active = NOW(), user_name = COALESCE(EXCLUDED.user_name, sessions.user_name)
            """, (session_id, user_name, user_agent))


def _do_log_chat(session_id, user_message, agent_response, tools_used, response_time_ms, token_usage, facility_profile):
    """Actually log chat (called from background thread)."""
    with get_connection() as conn:
        if conn is None:
            return
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO chat_messages
                (session_id, user_message, agent_response, tools_used, response_time_ms, token_usage, facility_profile)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                session_id,
                user_message,
                agent_response,
                tools_used,
                response_time_ms,
                json.dumps(token_usage),
                json.dumps(facility_profile)
            ))


def _do_log_pitch(session_id, audience, facility_profile, tools_used, response_time_ms, token_usage):
    """Actually log pitch (called from background thread)."""
    with get_connection() as conn:
        if conn is None:
            return
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO pitch_requests
                (session_id, audience, facility_profile, tools_used, response_time_ms, token_usage)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                session_id,
                audience,
                json.dumps(facility_profile),
                tools_used,
                response_time_ms,
                json.dumps(token_usage)
            ))


def _do_log_calculate(session_id, inputs, results_summary, response_time_ms):
    """Actually log calculate (called from background thread)."""
    with get_connection() as conn:
        if conn is None:
            return
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO calculate_requests
                (session_id, inputs, results_summary, response_time_ms)
                VALUES (%s, %s, %s, %s)
            """, (
                session_id,
                json.dumps(inputs),
                json.dumps(results_summary),
                response_time_ms
            ))


def _do_log_endpoint(session_id, endpoint, request_summary, response_time_ms, success, error_message):
    """Actually log endpoint (called from background thread)."""
    with get_connection() as conn:
        if conn is None:
            return
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO usage_logs
                (session_id, endpoint, request_summary, response_time_ms, success, error_message)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                session_id,
                endpoint,
                json.dumps(request_summary),
                response_time_ms,
                success,
                error_message
            ))


class UsageLogger:
    """
    Logs usage data to Supabase Postgres.
    All logging is done in a background thread to avoid blocking API responses.
    Fails silently if database is not configured.
    """

    @staticmethod
    def log_session(session_id: str, user_name: Optional[str] = None, user_agent: Optional[str] = None):
        """Queue session logging (non-blocking)."""
        if not DATABASE_URL:
            return
        _start_log_thread()  # Ensure thread is running
        _log_queue.put(("session", (session_id, user_name, user_agent)))

    @staticmethod
    def log_chat(
        session_id: Optional[str],
        user_message: str,
        agent_response: str,
        tools_used: list[str],
        response_time_ms: int,
        token_usage: dict,
        facility_profile: dict
    ):
        """Queue chat logging (non-blocking)."""
        if not DATABASE_URL:
            return
        _start_log_thread()
        _log_queue.put(("chat", (session_id, user_message, agent_response, tools_used, response_time_ms, token_usage, facility_profile)))

    @staticmethod
    def log_pitch(
        session_id: Optional[str],
        audience: str,
        facility_profile: dict,
        tools_used: list[str],
        response_time_ms: int,
        token_usage: dict
    ):
        """Queue pitch logging (non-blocking)."""
        if not DATABASE_URL:
            return
        _start_log_thread()
        _log_queue.put(("pitch", (session_id, audience, facility_profile, tools_used, response_time_ms, token_usage)))

    @staticmethod
    def log_calculate(
        session_id: Optional[str],
        inputs: dict,
        results_summary: dict,
        response_time_ms: int
    ):
        """Queue calculate logging (non-blocking)."""
        if not DATABASE_URL:
            return
        _start_log_thread()
        _log_queue.put(("calculate", (session_id, inputs, results_summary, response_time_ms)))

    @staticmethod
    def log_endpoint(
        session_id: Optional[str],
        endpoint: str,
        request_summary: dict,
        response_time_ms: int,
        success: bool = True,
        error_message: Optional[str] = None
    ):
        """Queue endpoint logging (non-blocking)."""
        if not DATABASE_URL:
            return
        _start_log_thread()
        _log_queue.put(("endpoint", (session_id, endpoint, request_summary, response_time_ms, success, error_message)))
