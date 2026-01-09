"""
Database connection and session management for Supabase Postgres.
Handles usage logging for chat, pitch, and calculate endpoints.
"""

import os
from contextlib import contextmanager
from datetime import datetime
from typing import Optional
import json

from dotenv import load_dotenv

load_dotenv()

# Database URL from Supabase
DATABASE_URL = os.getenv("DATABASE_URL")

# Global connection pool
_pool = None


def get_pool():
    """Get or create the connection pool."""
    global _pool
    if _pool is None and DATABASE_URL:
        try:
            import psycopg_pool
            _pool = psycopg_pool.ConnectionPool(DATABASE_URL, min_size=1, max_size=10)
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

    conn = pool.getconn()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        pool.putconn(conn)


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
        print("Database initialized successfully.")
        return True
    except Exception as e:
        print(f"Error initializing database: {e}")
        return False


class UsageLogger:
    """
    Logs usage data to Supabase Postgres.
    Fails silently if database is not configured - never blocks the main app.
    """

    @staticmethod
    def log_session(session_id: str, user_name: Optional[str] = None, user_agent: Optional[str] = None):
        """Create or update a session."""
        if not DATABASE_URL:
            return

        try:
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
        except Exception as e:
            print(f"Warning: Could not log session: {e}")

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
        """Log a chat interaction."""
        if not DATABASE_URL:
            return

        try:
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
        except Exception as e:
            print(f"Warning: Could not log chat: {e}")

    @staticmethod
    def log_pitch(
        session_id: Optional[str],
        audience: str,
        facility_profile: dict,
        tools_used: list[str],
        response_time_ms: int,
        token_usage: dict
    ):
        """Log a pitch request."""
        if not DATABASE_URL:
            return

        try:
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
        except Exception as e:
            print(f"Warning: Could not log pitch: {e}")

    @staticmethod
    def log_calculate(
        session_id: Optional[str],
        inputs: dict,
        results_summary: dict,
        response_time_ms: int
    ):
        """Log a calculate request."""
        if not DATABASE_URL:
            return

        try:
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
        except Exception as e:
            print(f"Warning: Could not log calculate: {e}")

    @staticmethod
    def log_endpoint(
        session_id: Optional[str],
        endpoint: str,
        request_summary: dict,
        response_time_ms: int,
        success: bool = True,
        error_message: Optional[str] = None
    ):
        """Log a general endpoint call."""
        if not DATABASE_URL:
            return

        try:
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
        except Exception as e:
            print(f"Warning: Could not log endpoint: {e}")
