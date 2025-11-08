import sqlite3
from datetime import datetime, timedelta

DB_PATH = "uar_demo.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.executescript(
    """
    DROP TABLE IF EXISTS access_grants;
    DROP TABLE IF EXISTS tickets;
    DROP TABLE IF EXISTS applications;
    DROP TABLE IF EXISTS users;
    """
)

cur.executescript(
    """
    CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        full_name TEXT NOT NULL,
        dept TEXT NOT NULL,
        manager_username TEXT,
        status TEXT NOT NULL CHECK (status IN ('active', 'inactive'))
    );

    CREATE TABLE applications (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        criticality TEXT NOT NULL CHECK (criticality IN ('low','medium','high'))
    );

    CREATE TABLE tickets (
        id INTEGER PRIMARY KEY,
        type TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ('open','closed')),
        created_at TEXT NOT NULL,
        closed_at TEXT,
        requester_username TEXT NOT NULL,
        description TEXT
    );

    CREATE TABLE access_grants (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL,
        app_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        granted_at TEXT NOT NULL,
        granted_by_username TEXT NOT NULL,
        ticket_id INTEGER,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (app_id) REFERENCES applications(id),
        FOREIGN KEY (ticket_id) REFERENCES tickets(id)
    );
    """
)

users = [
    ("jdoe",   "John Doe",   "Finance",   "mng_fin", "active"),
    ("asmith", "Alice Smith","Finance",   "mng_fin", "active"),
    ("bwilson","Bob Wilson", "IT",        "mng_it",  "active"),
    ("cnguyen","Chi Nguyen", "Engineering","mng_eng","active"),
    ("dlee",   "Dana Lee",   "Sales",     "mng_sales","inactive"),
    ("mng_fin","Mary Manager","Finance",  None,      "active"),
    ("mng_it", "Ian Infra",  "IT",        None,      "active"),
    ("mng_eng","Eve Eng",    "Engineering",None,     "active"),
    ("mng_sales","Sam Sales","Sales",     None,      "active"),
]

cur.executemany(
    "INSERT INTO users (username, full_name, dept, manager_username, status) VALUES (?,?,?,?,?)",
    users,
)

apps = [
    ("ERP",      "high"),
    ("Payroll",  "high"),
    ("CRM",      "medium"),
    ("Git",      "medium"),
    ("Prod_DB",  "high"),
]
cur.executemany(
    "INSERT INTO applications (name, criticality) VALUES (?,?)",
    apps,
)

cur.execute("SELECT id, username FROM users")
user_id_by_username = {u: i for i, u in cur.fetchall()}

cur.execute("SELECT id, name FROM applications")
app_id_by_name = {name: i for i, name in cur.fetchall()}

now = datetime.utcnow()

tickets = [
    ("access_request", "closed", now - timedelta(days=30), now - timedelta(days=29),
     "jdoe", "JDOE needs ERP_FINANCE_READ"),
    ("access_request", "closed", now - timedelta(days=20), now - timedelta(days=19),
     "asmith", "ASMITH needs Payroll_Read"),
    ("break_fix", "open", now - timedelta(days=1), None,
     "bwilson", "Temporary Git admin for hotfix"),
]

cur.executemany(
    "INSERT INTO tickets (type, status, created_at, closed_at, requester_username, description) "
    "VALUES (?,?,?,?,?,?)",
    [
        (t[0], t[1], t[2].isoformat(), t[3].isoformat() if t[3] else None, t[4], t[5])
        for t in tickets
    ],
)

cur.execute("SELECT id, description FROM tickets")
ticket_id_by_desc = {desc: i for i, desc in cur.fetchall()}

access_grants = [
    (
        user_id_by_username["jdoe"],
        app_id_by_name["ERP"],
        "FINANCE_READ",
        now - timedelta(days=28),
        "mng_fin",
        ticket_id_by_desc["JDOE needs ERP_FINANCE_READ"],
    ),
    (
        user_id_by_username["asmith"],
        app_id_by_name["Payroll"],
        "PAYROLL_READ",
        now - timedelta(days=18),
        "mng_fin",
        ticket_id_by_desc["ASMITH needs Payroll_Read"],
    ),
    (
        user_id_by_username["jdoe"],
        app_id_by_name["ERP"],
        "PAYABLES_WRITE",
        now - timedelta(days=10),
        "mng_fin",
        None,
    ),
    (
        user_id_by_username["dlee"],
        app_id_by_name["CRM"],
        "SALES_ADMIN",
        now - timedelta(days=60),
        "mng_sales",
        None,
    ),
    (
        user_id_by_username["bwilson"],
        app_id_by_name["Git"],
        "GIT_ADMIN",
        now - timedelta(days=2),
        "mng_it",
        ticket_id_by_desc["Temporary Git admin for hotfix"],
    ),
]

cur.executemany(
    "INSERT INTO access_grants (user_id, app_id, role, granted_at, granted_by_username, ticket_id) "
    "VALUES (?,?,?,?,?,?)",
    [
        (a[0], a[1], a[2], a[3].isoformat(), a[4], a[5])
        for a in access_grants
    ],
)

conn.commit()
conn.close()

print("Created uar_demo.db with fake users, apps, tickets, and access grants.")          AND ag.role = 'PAYABLES_WRITE'