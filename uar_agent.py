import argparse
import requests
import json
from datetime import datetime

API_BASE = "http://127.0.0.1:8000"


def fetch(endpoint: str):
    url = f"{API_BASE}/{endpoint}"
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.json()


def build_report():
    # Pull data from your UAR API
    data = {
        "unapproved_access": fetch("unapproved-access"),
        "stale_accounts": fetch("stale-accounts"),
        "sod_conflicts": fetch("sod-conflicts"),
    }

    # Start a markdown report
    now_str = datetime.now().isoformat(timespec="seconds")
    report = f"# User Access Review Report\n\nGenerated: {now_str}\n\n"

    for key, value in data.items():
        title = key.replace("_", " ").title()
        report += f"## {title}\n\n"
        report += "```json\n"
        report += json.dumps(value, indent=2)
        report += "\n```\n\n"

    filename = f"uar_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"Report written to {filename}")


def fetch_local_user_access(username: str):
    """
    Query the local SQLite DB directly using the same SQL as the API route.
    This allows generating a report without a running API server.
    """
    import sqlite3

    sql = """
    SELECT
        u.username,
        u.full_name,
        u.dept,
        u.status,
        a.name AS app_name,
        ag.role,
        ag.granted_at,
        ag.granted_by_username,
        ag.ticket_id
    FROM access_grants ag
    JOIN users u ON ag.user_id = u.id
    JOIN applications a ON ag.app_id = a.id
    WHERE u.username = ?
    ORDER BY a.name;
    """
    conn = sqlite3.connect("uar_demo.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql, (username,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return {"username": username, "grants": rows}


def build_user_report(username: str, use_http: bool = True):
    """Generate a markdown report for a specific user by username.

    If use_http is True the script will call the running API at API_BASE; if False
    it will query the local DB via `uar_api.query_db`.
    """
    if use_http:
        try:
            data = fetch(f"user-access/{username}")
        except Exception as exc:
            raise RuntimeError(f"HTTP fetch failed: {exc}") from exc
    else:
        data = fetch_local_user_access(username)

    now_str = datetime.now().isoformat(timespec="seconds")
    report = f"# User Access Report for {username}\n\nGenerated: {now_str}\n\n"
    report += "```json\n"
    report += json.dumps(data, indent=2)
    report += "\n```\n"

    filename = f"uar_user_report_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"User report written to {filename}")


def _cli():
    p = argparse.ArgumentParser(description="UAR report tools")
    p.add_argument("--report", choices=["summary", "user-access"], default="summary",
                   help="Which report to generate: 'summary' (all endpoints) or 'user-access'")
    p.add_argument("--username", help="Username for user-access report")
    p.add_argument("--local", action="store_true",
                   help="Query local DB instead of HTTP API (no server required)")
    args = p.parse_args()

    if args.report == "summary":
        build_report()
    else:
        if not args.username:
            p.error("--username is required for user-access report")
        build_user_report(args.username, use_http=not args.local)


if __name__ == "__main__":
    _cli()
