"""
Review Agent - Analyzes usage data and generates insights for improving the ROI tool.
Runs daily to identify patterns, gaps, and opportunities.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Optional

from anthropic import Anthropic
from dotenv import load_dotenv

from database import get_connection, DATABASE_URL
from token_tracker import TokenTracker, MODEL_CONFIG

load_dotenv()


class ReviewAgent:
    """
    Analyzes usage logs to generate actionable insights for improving
    the chat agent, pitch agent, and overall tool experience.
    """

    def __init__(self):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model_id = MODEL_CONFIG["sonnet"]["model_id"]

    def get_daily_stats(self, days_back: int = 1) -> dict:
        """
        Query database for usage statistics over the specified period.
        """
        if not DATABASE_URL:
            return {"error": "Database not configured"}

        since_date = datetime.now() - timedelta(days=days_back)

        stats = {
            "period": {
                "days": days_back,
                "since": since_date.isoformat(),
                "until": datetime.now().isoformat()
            },
            "calculations": {"count": 0, "avg_response_ms": 0, "facilities": []},
            "chats": {"count": 0, "messages": [], "tools_used": {}, "avg_response_ms": 0},
            "pitches": {"count": 0, "by_audience": {}, "avg_response_ms": 0},
            "sessions": {"count": 0, "unique_sessions": []},
            "errors": []
        }

        try:
            with get_connection() as conn:
                if conn is None:
                    return {"error": "Could not connect to database"}

                with conn.cursor() as cur:
                    # Calculate requests
                    cur.execute("""
                        SELECT COUNT(*), AVG(response_time_ms),
                               json_agg(json_build_object(
                                   'or_count', inputs->>'or_count',
                                   'block_util', inputs->>'block_utilization_pct',
                                   'cancel_rate', inputs->>'cancellation_rate_pct',
                                   'net_benefit', results_summary->>'realistic_net_benefit'
                               )) as facilities
                        FROM calculate_requests
                        WHERE timestamp > %s
                    """, (since_date,))
                    row = cur.fetchone()
                    if row and row[0]:
                        stats["calculations"]["count"] = row[0]
                        stats["calculations"]["avg_response_ms"] = int(row[1] or 0)
                        stats["calculations"]["facilities"] = row[2] or []

                    # Chat messages
                    cur.execute("""
                        SELECT COUNT(*), AVG(response_time_ms),
                               json_agg(json_build_object(
                                   'question', user_message,
                                   'tools', tools_used,
                                   'response_time_ms', response_time_ms
                               ) ORDER BY timestamp DESC) as messages
                        FROM chat_messages
                        WHERE timestamp > %s
                    """, (since_date,))
                    row = cur.fetchone()
                    if row and row[0]:
                        stats["chats"]["count"] = row[0]
                        stats["chats"]["avg_response_ms"] = int(row[1] or 0)
                        stats["chats"]["messages"] = row[2] or []

                    # Count tools used across all chats
                    cur.execute("""
                        SELECT unnest(tools_used) as tool, COUNT(*) as count
                        FROM chat_messages
                        WHERE timestamp > %s AND tools_used IS NOT NULL
                        GROUP BY tool
                        ORDER BY count DESC
                    """, (since_date,))
                    for row in cur.fetchall():
                        stats["chats"]["tools_used"][row[0]] = row[1]

                    # Pitch requests
                    cur.execute("""
                        SELECT COUNT(*), AVG(response_time_ms)
                        FROM pitch_requests
                        WHERE timestamp > %s
                    """, (since_date,))
                    row = cur.fetchone()
                    if row and row[0]:
                        stats["pitches"]["count"] = row[0]
                        stats["pitches"]["avg_response_ms"] = int(row[1] or 0)

                    # Pitches by audience
                    cur.execute("""
                        SELECT audience, COUNT(*) as count
                        FROM pitch_requests
                        WHERE timestamp > %s
                        GROUP BY audience
                        ORDER BY count DESC
                    """, (since_date,))
                    for row in cur.fetchall():
                        stats["pitches"]["by_audience"][row[0]] = row[1]

                    # Sessions
                    cur.execute("""
                        SELECT COUNT(DISTINCT session_id)
                        FROM sessions
                        WHERE last_active > %s
                    """, (since_date,))
                    row = cur.fetchone()
                    stats["sessions"]["count"] = row[0] if row else 0

                    # Errors
                    cur.execute("""
                        SELECT endpoint, error_message, timestamp
                        FROM usage_logs
                        WHERE timestamp > %s AND success = FALSE
                        ORDER BY timestamp DESC
                        LIMIT 10
                    """, (since_date,))
                    for row in cur.fetchall():
                        stats["errors"].append({
                            "endpoint": row[0],
                            "error": row[1],
                            "timestamp": row[2].isoformat() if row[2] else None
                        })

            return stats

        except Exception as e:
            return {"error": str(e)}

    def generate_insights(self, stats: dict, tracker: Optional[TokenTracker] = None) -> dict:
        """
        Use Claude to analyze the stats and generate actionable insights.
        """
        if "error" in stats:
            return {"error": stats["error"], "insights": None}

        # Build a summary for Claude to analyze
        summary = f"""
## Usage Statistics (Last {stats['period']['days']} day(s))

### Overview
- **Calculations**: {stats['calculations']['count']} (avg {stats['calculations']['avg_response_ms']}ms)
- **Chat messages**: {stats['chats']['count']} (avg {stats['chats']['avg_response_ms']}ms)
- **Pitch requests**: {stats['pitches']['count']} (avg {stats['pitches']['avg_response_ms']}ms)
- **Unique sessions**: {stats['sessions']['count']}
- **Errors**: {len(stats['errors'])}

### Chat Tool Usage
{json.dumps(stats['chats']['tools_used'], indent=2) if stats['chats']['tools_used'] else 'No chat activity'}

### Pitch Audiences
{json.dumps(stats['pitches']['by_audience'], indent=2) if stats['pitches']['by_audience'] else 'No pitch activity'}

### Chat Questions Asked
"""
        # Add chat questions (limit to 20)
        if stats['chats']['messages']:
            for i, msg in enumerate(stats['chats']['messages'][:20]):
                tools = ', '.join(msg.get('tools') or ['no tools'])
                summary += f"\n{i+1}. \"{msg.get('question', '')[:100]}\" (tools: {tools})"
        else:
            summary += "\nNo chat messages recorded."

        # Add facility profiles
        summary += "\n\n### Facility Profiles Analyzed\n"
        if stats['calculations']['facilities']:
            for i, f in enumerate(stats['calculations']['facilities'][:10]):
                if f:
                    summary += f"\n- {f.get('or_count', '?')} ORs, {f.get('block_util', '?')}% block util, {f.get('cancel_rate', '?')}% cancel rate → ${f.get('net_benefit', '?')} net benefit"
        else:
            summary += "No calculations recorded."

        # Add errors
        if stats['errors']:
            summary += "\n\n### Errors\n"
            for err in stats['errors']:
                summary += f"\n- {err['endpoint']}: {err['error']}"

        # Get Claude's analysis
        system_prompt = """You are an analytics expert reviewing usage data for an ROI calculator tool used by sales teams.

Your job is to identify:
1. **Patterns**: What questions do users ask most? What tools get used?
2. **Gaps**: Questions that seem hard to answer (multiple tools, long response times)
3. **Opportunities**: Features or improvements that would help users
4. **Issues**: Any errors or concerning patterns

Be concise and actionable. Focus on insights that would help improve the tool.
Format your response with clear sections and bullet points."""

        response = self.client.messages.create(
            model=self.model_id,
            max_tokens=1500,
            system=system_prompt,
            messages=[{
                "role": "user",
                "content": f"Analyze this usage data and provide insights:\n\n{summary}"
            }]
        )

        if tracker:
            tracker.log_call(
                agent_name="review",
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens
            )

        insights_text = response.content[0].text if response.content else "No insights generated"

        return {
            "period": stats["period"],
            "summary": {
                "calculations": stats["calculations"]["count"],
                "chats": stats["chats"]["count"],
                "pitches": stats["pitches"]["count"],
                "sessions": stats["sessions"]["count"],
                "errors": len(stats["errors"])
            },
            "top_tools": stats["chats"]["tools_used"],
            "top_audiences": stats["pitches"]["by_audience"],
            "insights": insights_text,
            "raw_stats": stats
        }

    def generate_daily_report(self, tracker: Optional[TokenTracker] = None) -> dict:
        """
        Generate a complete daily report with stats and AI insights.
        """
        # Get yesterday's stats by default
        stats = self.get_daily_stats(days_back=1)
        return self.generate_insights(stats, tracker)

    def generate_weekly_report(self, tracker: Optional[TokenTracker] = None) -> dict:
        """
        Generate a weekly report with stats and AI insights.
        """
        stats = self.get_daily_stats(days_back=7)
        return self.generate_insights(stats, tracker)
