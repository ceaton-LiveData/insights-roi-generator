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
                elif log_type == "analyze":
                    _do_log_analyze(*args)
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

                # Analyze requests - full analysis with 3 LLM agents
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS analyze_requests (
                        id SERIAL PRIMARY KEY,
                        timestamp TIMESTAMP DEFAULT NOW(),
                        session_id VARCHAR(64),
                        or_count INTEGER,
                        recommended_scenario VARCHAR(20),
                        response_time_ms INTEGER,
                        token_usage JSONB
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
                    CREATE INDEX IF NOT EXISTS idx_analyze_requests_timestamp ON analyze_requests(timestamp);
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


def _do_log_analyze(session_id, or_count, recommended_scenario, response_time_ms, token_usage):
    """Actually log analyze request (called from background thread)."""
    with get_connection() as conn:
        if conn is None:
            return
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO analyze_requests
                (session_id, or_count, recommended_scenario, response_time_ms, token_usage)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                session_id,
                or_count,
                recommended_scenario,
                response_time_ms,
                json.dumps(token_usage)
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

    @staticmethod
    def log_analyze(
        session_id: Optional[str],
        or_count: int,
        recommended_scenario: str,
        response_time_ms: int,
        token_usage: dict
    ):
        """Queue analyze logging (non-blocking)."""
        if not DATABASE_URL:
            return
        _start_log_thread()
        _log_queue.put(("analyze", (session_id, or_count, recommended_scenario, response_time_ms, token_usage)))


# ============================================================================
# Admin Query Functions (for Admin Dashboard)
# ============================================================================

def admin_get_cost_summary() -> dict:
    """
    Get cost summary: total costs, token usage, grouped by time period.
    Returns costs for today, this week, this month, and all-time.
    """
    if not DATABASE_URL:
        return {"error": "Database not configured"}

    result = {
        "total": {"cost_usd": 0, "input_tokens": 0, "output_tokens": 0, "api_calls": 0},
        "today": {"cost_usd": 0, "input_tokens": 0, "output_tokens": 0, "api_calls": 0},
        "week": {"cost_usd": 0, "input_tokens": 0, "output_tokens": 0, "api_calls": 0},
        "month": {"cost_usd": 0, "input_tokens": 0, "output_tokens": 0, "api_calls": 0},
    }

    try:
        with get_connection() as conn:
            if conn is None:
                return {"error": "Could not connect to database"}

            with conn.cursor() as cur:
                # Chat messages costs
                cur.execute("""
                    SELECT
                        COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0) as total_cost,
                        COALESCE(SUM((token_usage->>'total_input')::integer), 0) as input_tokens,
                        COALESCE(SUM((token_usage->>'total_output')::integer), 0) as output_tokens,
                        COUNT(*) as calls,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_today,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '7 days' THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_week,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '30 days' THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_month,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE THEN 1 END) as calls_today,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '7 days' THEN 1 END) as calls_week,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '30 days' THEN 1 END) as calls_month
                    FROM chat_messages
                    WHERE token_usage IS NOT NULL
                """)
                row = cur.fetchone()
                if row:
                    result["total"]["cost_usd"] += float(row[0] or 0)
                    result["total"]["input_tokens"] += int(row[1] or 0)
                    result["total"]["output_tokens"] += int(row[2] or 0)
                    result["total"]["api_calls"] += int(row[3] or 0)
                    result["today"]["cost_usd"] += float(row[4] or 0)
                    result["week"]["cost_usd"] += float(row[5] or 0)
                    result["month"]["cost_usd"] += float(row[6] or 0)
                    result["today"]["api_calls"] += int(row[7] or 0)
                    result["week"]["api_calls"] += int(row[8] or 0)
                    result["month"]["api_calls"] += int(row[9] or 0)

                # Pitch requests costs
                cur.execute("""
                    SELECT
                        COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0) as total_cost,
                        COALESCE(SUM((token_usage->>'total_input')::integer), 0) as input_tokens,
                        COALESCE(SUM((token_usage->>'total_output')::integer), 0) as output_tokens,
                        COUNT(*) as calls,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_today,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '7 days' THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_week,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '30 days' THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_month,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE THEN 1 END) as calls_today,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '7 days' THEN 1 END) as calls_week,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '30 days' THEN 1 END) as calls_month
                    FROM pitch_requests
                    WHERE token_usage IS NOT NULL
                """)
                row = cur.fetchone()
                if row:
                    result["total"]["cost_usd"] += float(row[0] or 0)
                    result["total"]["input_tokens"] += int(row[1] or 0)
                    result["total"]["output_tokens"] += int(row[2] or 0)
                    result["total"]["api_calls"] += int(row[3] or 0)
                    result["today"]["cost_usd"] += float(row[4] or 0)
                    result["week"]["cost_usd"] += float(row[5] or 0)
                    result["month"]["cost_usd"] += float(row[6] or 0)
                    result["today"]["api_calls"] += int(row[7] or 0)
                    result["week"]["api_calls"] += int(row[8] or 0)
                    result["month"]["api_calls"] += int(row[9] or 0)

                # Analyze requests costs
                cur.execute("""
                    SELECT
                        COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0) as total_cost,
                        COALESCE(SUM((token_usage->>'total_input')::integer), 0) as input_tokens,
                        COALESCE(SUM((token_usage->>'total_output')::integer), 0) as output_tokens,
                        COUNT(*) as calls,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_today,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '7 days' THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_week,
                        COALESCE(SUM(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '30 days' THEN (token_usage->>'cost_usd')::numeric ELSE 0 END), 0) as cost_month,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE THEN 1 END) as calls_today,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '7 days' THEN 1 END) as calls_week,
                        COUNT(CASE WHEN timestamp >= CURRENT_DATE - INTERVAL '30 days' THEN 1 END) as calls_month
                    FROM analyze_requests
                    WHERE token_usage IS NOT NULL
                """)
                row = cur.fetchone()
                if row:
                    result["total"]["cost_usd"] += float(row[0] or 0)
                    result["total"]["input_tokens"] += int(row[1] or 0)
                    result["total"]["output_tokens"] += int(row[2] or 0)
                    result["total"]["api_calls"] += int(row[3] or 0)
                    result["today"]["cost_usd"] += float(row[4] or 0)
                    result["week"]["cost_usd"] += float(row[5] or 0)
                    result["month"]["cost_usd"] += float(row[6] or 0)
                    result["today"]["api_calls"] += int(row[7] or 0)
                    result["week"]["api_calls"] += int(row[8] or 0)
                    result["month"]["api_calls"] += int(row[9] or 0)

        return result
    except Exception as e:
        return {"error": str(e)}


def admin_get_daily_costs(days_back: int = 30) -> list:
    """
    Get daily cost breakdown for the specified number of days.
    Returns list of {date, cost_usd, chat_calls, pitch_calls, analyze_calls, calculations}.
    """
    if not DATABASE_URL:
        return []

    try:
        with get_connection() as conn:
            if conn is None:
                return []

            with conn.cursor() as cur:
                cur.execute("""
                    WITH daily_chat AS (
                        SELECT
                            DATE(timestamp) as day,
                            COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0) as cost,
                            COUNT(*) as calls
                        FROM chat_messages
                        WHERE timestamp >= CURRENT_DATE - %s * INTERVAL '1 day'
                        GROUP BY DATE(timestamp)
                    ),
                    daily_pitch AS (
                        SELECT
                            DATE(timestamp) as day,
                            COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0) as cost,
                            COUNT(*) as calls
                        FROM pitch_requests
                        WHERE timestamp >= CURRENT_DATE - %s * INTERVAL '1 day'
                        GROUP BY DATE(timestamp)
                    ),
                    daily_analyze AS (
                        SELECT
                            DATE(timestamp) as day,
                            COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0) as cost,
                            COUNT(*) as calls
                        FROM analyze_requests
                        WHERE timestamp >= CURRENT_DATE - %s * INTERVAL '1 day'
                        GROUP BY DATE(timestamp)
                    ),
                    daily_calc AS (
                        SELECT
                            DATE(timestamp) as day,
                            COUNT(*) as calls
                        FROM calculate_requests
                        WHERE timestamp >= CURRENT_DATE - %s * INTERVAL '1 day'
                        GROUP BY DATE(timestamp)
                    ),
                    all_days AS (
                        SELECT generate_series(
                            CURRENT_DATE - %s * INTERVAL '1 day',
                            CURRENT_DATE,
                            '1 day'::interval
                        )::date as day
                    )
                    SELECT
                        ad.day,
                        COALESCE(dc.cost, 0) + COALESCE(dp.cost, 0) + COALESCE(da.cost, 0) as total_cost,
                        COALESCE(dc.calls, 0) as chat_calls,
                        COALESCE(dp.calls, 0) as pitch_calls,
                        COALESCE(da.calls, 0) as analyze_calls,
                        COALESCE(dcalc.calls, 0) as calculations
                    FROM all_days ad
                    LEFT JOIN daily_chat dc ON dc.day = ad.day
                    LEFT JOIN daily_pitch dp ON dp.day = ad.day
                    LEFT JOIN daily_analyze da ON da.day = ad.day
                    LEFT JOIN daily_calc dcalc ON dcalc.day = ad.day
                    ORDER BY ad.day DESC
                """, (days_back, days_back, days_back, days_back, days_back))

                results = []
                for row in cur.fetchall():
                    results.append({
                        "date": row[0].isoformat() if row[0] else None,
                        "cost_usd": float(row[1] or 0),
                        "chat_calls": int(row[2] or 0),
                        "pitch_calls": int(row[3] or 0),
                        "analyze_calls": int(row[4] or 0),
                        "calculations": int(row[5] or 0)
                    })
                return results
    except Exception as e:
        print(f"Error in admin_get_daily_costs: {e}")
        return []


def admin_get_usage_by_endpoint() -> dict:
    """
    Get usage breakdown by endpoint type.
    Returns counts and costs for chat, pitch, calculate, analyze.
    """
    if not DATABASE_URL:
        return {}

    try:
        with get_connection() as conn:
            if conn is None:
                return {}

            with conn.cursor() as cur:
                result = {}

                # Chat
                cur.execute("""
                    SELECT COUNT(*),
                           COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0),
                           AVG(response_time_ms)
                    FROM chat_messages
                """)
                row = cur.fetchone()
                result["chat"] = {
                    "count": int(row[0] or 0),
                    "cost_usd": float(row[1] or 0),
                    "avg_response_ms": int(row[2] or 0)
                }

                # Pitch
                cur.execute("""
                    SELECT COUNT(*),
                           COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0),
                           AVG(response_time_ms)
                    FROM pitch_requests
                """)
                row = cur.fetchone()
                result["pitch"] = {
                    "count": int(row[0] or 0),
                    "cost_usd": float(row[1] or 0),
                    "avg_response_ms": int(row[2] or 0)
                }

                # Analyze
                cur.execute("""
                    SELECT COUNT(*),
                           COALESCE(SUM((token_usage->>'cost_usd')::numeric), 0),
                           AVG(response_time_ms)
                    FROM analyze_requests
                """)
                row = cur.fetchone()
                result["analyze"] = {
                    "count": int(row[0] or 0),
                    "cost_usd": float(row[1] or 0),
                    "avg_response_ms": int(row[2] or 0)
                }

                # Calculate
                cur.execute("""
                    SELECT COUNT(*), AVG(response_time_ms)
                    FROM calculate_requests
                """)
                row = cur.fetchone()
                result["calculate"] = {
                    "count": int(row[0] or 0),
                    "cost_usd": 0,  # No API cost for pure Python calculations
                    "avg_response_ms": int(row[1] or 0)
                }

                return result
    except Exception as e:
        return {"error": str(e)}


def admin_get_recent_errors(limit: int = 50) -> list:
    """
    Get recent errors from usage logs.
    """
    if not DATABASE_URL:
        return []

    try:
        with get_connection() as conn:
            if conn is None:
                return []

            with conn.cursor() as cur:
                cur.execute("""
                    SELECT timestamp, session_id, endpoint, error_message
                    FROM usage_logs
                    WHERE success = FALSE AND error_message IS NOT NULL
                    ORDER BY timestamp DESC
                    LIMIT %s
                """, (limit,))

                results = []
                for row in cur.fetchall():
                    results.append({
                        "timestamp": row[0].isoformat() if row[0] else None,
                        "session_id": row[1],
                        "endpoint": row[2],
                        "error": row[3]
                    })
                return results
    except Exception as e:
        return []


def admin_get_session_stats() -> dict:
    """
    Get session statistics.
    """
    if not DATABASE_URL:
        return {}

    try:
        with get_connection() as conn:
            if conn is None:
                return {}

            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        COUNT(*) as total_sessions,
                        COUNT(CASE WHEN last_active >= CURRENT_DATE THEN 1 END) as today,
                        COUNT(CASE WHEN last_active >= CURRENT_DATE - INTERVAL '7 days' THEN 1 END) as week,
                        COUNT(CASE WHEN last_active >= CURRENT_DATE - INTERVAL '30 days' THEN 1 END) as month
                    FROM sessions
                """)
                row = cur.fetchone()
                return {
                    "total": int(row[0] or 0),
                    "today": int(row[1] or 0),
                    "week": int(row[2] or 0),
                    "month": int(row[3] or 0)
                }
    except Exception as e:
        return {"error": str(e)}
