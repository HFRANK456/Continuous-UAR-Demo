from fastapi import FastAPI
import sqlite3
from typing import List, Dict, Any

DB_PATH = "uar_demo.db"

app = FastAPI(title="UAR Demo API")


def query_db(sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/user-access/{username}")
def get_user_access(username: str):
    """
    All access grants for a given user.
    """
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
    rows = query_db(sql, (username,))
    return {"username": username, "grants": rows}


@app.get("/unapproved-access")
def get_unapproved_access():
    """
    Grants that have no ticket_id (potential violations).
    """
    sql = """
    SELECT
        u.username,
        u.full_name,
        a.name AS app_name,
        ag.role,
        ag.granted_at,
        ag.granted_by_username
    FROM access_grants ag
    JOIN users u ON ag.user_id = u.id
    JOIN applications a ON ag.app_id = a.id
    WHERE ag.ticket_id IS NULL;
    """
    return {"unapproved": query_db(sql)}


@app.get("/stale-accounts")
def get_stale_accounts():
    """
    Inactive users who still have any access.
    """
    sql = """
    SELECT
        u.username,
        u.full_name,
        u.status,
        a.name AS app_name,
        ag.role,
        ag.granted_at
    FROM access_grants ag
    JOIN users u ON ag.user_id = u.id
    JOIN applications a ON ag.app_id = a.id
    WHERE u.status = 'inactive';
    """
    return {"stale_accounts": query_db(sql)}


@app.get("/sod-conflicts")
def get_sod_conflicts():
    """
    Very simple SOD rule: same user has both FINANCE_READ and PAYABLES_WRITE on ERP.
    """
    sql = """
    SELECT
        u.username,
        u.full_name
    FROM users u
    WHERE EXISTS (
        SELECT 1 FROM access_grants ag
        JOIN applications a ON ag.app_id = a.id
        WHERE ag.user_id = u.id
          AND a.name = 'ERP'
          AND ag.role = 'FINANCE_READ'
    )
      AND EXISTS (
        SELECT 1 FROM access_grants ag
        JOIN applications a ON ag.app_id = a.id
        WHERE ag.user_id = u.id
          AND a.name = 'ERP'
          AND ag.role = 'PAYABLES_WRITE'
    );
    """
    users = query_db(sql)
    return {"sod_conflicts": users}



