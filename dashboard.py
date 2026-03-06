"""
Data Integrity & Reporting Dashboard
======================================
Author  : Vamshi Vadde
GitHub  : https://github.com/vamshi031299/sql-data-integrity-dashboard
Purpose : Simulate backend data validation using SQL — detect orphaned records,
          broken foreign keys, and generate operational summary reports.
          Uses SQLite (built into Python — no installation needed).
"""

import sqlite3
import os
from datetime import datetime


DB_FILE = "support_db.sqlite"


# ── Database Setup ────────────────────────────────────────────────────────────
def create_database(conn):
    """Create tables simulating a real IT support application database."""
    cur = conn.cursor()

    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            username    TEXT NOT NULL,
            email       TEXT NOT NULL,
            department  TEXT,
            active      INTEGER DEFAULT 1
        )
    """)

    # Tickets table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id   INTEGER PRIMARY KEY,
            user_id     INTEGER,
            title       TEXT NOT NULL,
            priority    TEXT CHECK(priority IN ('P1','P2','P3','P4')),
            status      TEXT CHECK(status IN ('Open','In Progress','Resolved','Closed')),
            created_at  TEXT,
            resolved_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # Ticket comments table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ticket_comments (
            comment_id  INTEGER PRIMARY KEY,
            ticket_id   INTEGER,
            agent       TEXT,
            comment     TEXT,
            created_at  TEXT,
            FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
        )
    """)

    # Assets table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            asset_id    INTEGER PRIMARY KEY,
            asset_name  TEXT,
            assigned_to INTEGER,
            asset_type  TEXT,
            status      TEXT
        )
    """)

    conn.commit()
    print("[+] Database tables created.")


def seed_data(conn):
    """Insert sample data including intentional integrity issues."""
    cur = conn.cursor()

    # Users
    users = [
        (1, "vamshi.v",    "vamshi@company.com",   "IT Support",  1),
        (2, "priya.k",     "priya@company.com",    "Finance",     1),
        (3, "rajan.m",     "rajan@company.com",    "HR",          1),
        (4, "anitha.r",    "anitha@company.com",   "Operations",  0),
        (5, "deleted_usr", "deleted@company.com",  "Unknown",     0),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO users VALUES (?,?,?,?,?)", users
    )

    # Tickets (some reference non-existent user_id 99 — orphaned)
    tickets = [
        (101, 1,  "Outlook not syncing emails",         "P2", "Resolved",    "2024-03-01 09:00", "2024-03-01 10:30"),
        (102, 2,  "Cannot access SharePoint folder",    "P3", "Closed",      "2024-03-01 10:00", "2024-03-01 14:00"),
        (103, 3,  "VPN disconnects every 10 minutes",   "P1", "In Progress", "2024-03-01 11:00", None),
        (104, 99, "Laptop keyboard not working",        "P3", "Open",        "2024-03-01 12:00", None),  # orphaned
        (105, 99, "Software installation request",      "P4", "Open",        "2024-03-01 13:00", None),  # orphaned
        (106, 4,  "Password reset required",            "P2", "Resolved",    "2024-03-01 14:00", "2024-03-01 14:15"),
        (107, 1,  "Excel crashing on large files",      "P2", "Open",        "2024-03-02 09:00", None),
        (108, 2,  "Printer offline in Finance dept",    "P1", "In Progress", "2024-03-02 10:00", None),
        (109, 3,  "Monitor flickering issue",           "P3", "Resolved",    "2024-03-02 11:00", "2024-03-02 13:00"),
        (110, 1,  "AWS console access request",         "P2", "Closed",      "2024-03-02 12:00", "2024-03-02 15:00"),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO tickets VALUES (?,?,?,?,?,?,?)", tickets
    )

    # Comments (some reference ticket_id 999 — orphaned)
    comments = [
        (1, 101, "vamshi.v",  "Reconfigured Outlook profile. Issue resolved.",        "2024-03-01 10:25"),
        (2, 102, "priya.k",   "Permissions updated by admin. Access granted.",         "2024-03-01 13:55"),
        (3, 103, "support",   "Escalated to network team. VPN config under review.",  "2024-03-01 12:00"),
        (4, 999, "agent_x",   "Comment on deleted ticket.",                           "2024-03-01 15:00"),  # orphaned
        (5, 999, "agent_y",   "Another comment on deleted ticket.",                   "2024-03-01 16:00"),  # orphaned
        (6, 107, "vamshi.v",  "Investigating Excel add-in conflicts.",                "2024-03-02 09:30"),
        (7, 108, "support",   "Printer driver reinstalled. Testing in progress.",     "2024-03-02 10:45"),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO ticket_comments VALUES (?,?,?,?,?)", comments
    )

    # Assets (some assigned to non-existent user 99)
    assets = [
        (1, "Laptop-001",   1,  "Laptop",  "Active"),
        (2, "Monitor-002",  2,  "Monitor", "Active"),
        (3, "Keyboard-003", 99, "Keyboard","Active"),   # orphaned
        (4, "Headset-004",  3,  "Headset", "Active"),
        (5, "Docking-005",  99, "Docking", "Inactive"), # orphaned
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO assets VALUES (?,?,?,?,?)", assets
    )

    conn.commit()
    print("[+] Sample data inserted.")


# ── Validation Queries ────────────────────────────────────────────────────────
def check_orphaned_tickets(conn):
    """Find tickets with no matching user in users table."""
    cur = conn.cursor()
    cur.execute("""
        SELECT t.ticket_id, t.user_id, t.title, t.status, t.created_at
        FROM tickets t
        LEFT JOIN users u ON t.user_id = u.user_id
        WHERE u.user_id IS NULL
        ORDER BY t.ticket_id
    """)
    return cur.fetchall()


def check_orphaned_comments(conn):
    """Find comments referencing tickets that no longer exist."""
    cur = conn.cursor()
    cur.execute("""
        SELECT c.comment_id, c.ticket_id, c.agent, c.comment
        FROM ticket_comments c
        LEFT JOIN tickets t ON c.ticket_id = t.ticket_id
        WHERE t.ticket_id IS NULL
    """)
    return cur.fetchall()


def check_orphaned_assets(conn):
    """Find assets assigned to users that don't exist."""
    cur = conn.cursor()
    cur.execute("""
        SELECT a.asset_id, a.asset_name, a.assigned_to, a.asset_type
        FROM assets a
        LEFT JOIN users u ON a.assigned_to = u.user_id
        WHERE u.user_id IS NULL
    """)
    return cur.fetchall()


def ticket_summary_by_priority(conn):
    """Ticket count and resolution rate grouped by priority."""
    cur = conn.cursor()
    cur.execute("""
        SELECT
            priority,
            COUNT(*) AS total,
            SUM(CASE WHEN status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS resolved,
            SUM(CASE WHEN status IN ('Open','In Progress') THEN 1 ELSE 0 END) AS open
        FROM tickets
        WHERE user_id IN (SELECT user_id FROM users)
        GROUP BY priority
        ORDER BY priority
    """)
    return cur.fetchall()


def ticket_summary_by_status(conn):
    """Total ticket counts by current status."""
    cur = conn.cursor()
    cur.execute("""
        SELECT status, COUNT(*) as count
        FROM tickets
        GROUP BY status
        ORDER BY count DESC
    """)
    return cur.fetchall()


def top_users_by_tickets(conn):
    """Which users raised the most tickets."""
    cur = conn.cursor()
    cur.execute("""
        SELECT u.username, u.department, COUNT(t.ticket_id) AS ticket_count
        FROM users u
        LEFT JOIN tickets t ON u.user_id = t.user_id
        GROUP BY u.user_id
        ORDER BY ticket_count DESC
        LIMIT 5
    """)
    return cur.fetchall()


# ── Report Generator ─────────────────────────────────────────────────────────
def generate_report(conn, output_file="integrity_report.txt"):
    orphaned_tickets  = check_orphaned_tickets(conn)
    orphaned_comments = check_orphaned_comments(conn)
    orphaned_assets   = check_orphaned_assets(conn)
    priority_summary  = ticket_summary_by_priority(conn)
    status_summary    = ticket_summary_by_status(conn)
    top_users         = top_users_by_tickets(conn)

    report_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("=" * 65)
    lines.append("      DATA INTEGRITY & REPORTING DASHBOARD")
    lines.append("      IT Support Ticket System — Validation Report")
    lines.append("=" * 65)
    lines.append(f"  Report Generated : {report_time}")
    lines.append(f"  Database         : {DB_FILE}")
    lines.append("=" * 65)

    # ── Integrity Issues ──
    total_issues = len(orphaned_tickets) + len(orphaned_comments) + len(orphaned_assets)
    status_icon = "✅ CLEAN" if total_issues == 0 else f"⚠️  {total_issues} ISSUES FOUND"
    lines.append(f"\n[ DATA INTEGRITY STATUS: {status_icon} ]\n")

    lines.append(f"  Orphaned Tickets   (no matching user)   : {len(orphaned_tickets)}")
    lines.append(f"  Orphaned Comments  (no matching ticket) : {len(orphaned_comments)}")
    lines.append(f"  Orphaned Assets    (no matching user)   : {len(orphaned_assets)}")

    if orphaned_tickets:
        lines.append("\n  --- Orphaned Tickets ---")
        for row in orphaned_tickets:
            lines.append(f"  Ticket #{row[0]} | user_id={row[1]} | {row[2]} | Status: {row[3]}")

    if orphaned_comments:
        lines.append("\n  --- Orphaned Comments ---")
        for row in orphaned_comments:
            lines.append(f"  Comment #{row[0]} | ticket_id={row[1]} | Agent: {row[2]}")

    if orphaned_assets:
        lines.append("\n  --- Orphaned Assets ---")
        for row in orphaned_assets:
            lines.append(f"  Asset #{row[0]} | {row[1]} | assigned_to user_id={row[2]} | Type: {row[3]}")

    # ── Ticket Summary ──
    lines.append("\n[ TICKET SUMMARY BY PRIORITY ]\n")
    lines.append(f"  {'Priority':<10} {'Total':>6} {'Resolved':>10} {'Open':>8}")
    lines.append(f"  {'-'*10} {'-'*6} {'-'*10} {'-'*8}")
    for row in priority_summary:
        lines.append(f"  {row[0]:<10} {row[1]:>6} {row[2]:>10} {row[3]:>8}")

    lines.append("\n[ TICKET SUMMARY BY STATUS ]\n")
    for row in status_summary:
        bar = "█" * (row[1] * 4)
        lines.append(f"  {row[0]:<15} {row[1]:>3}  {bar}")

    lines.append("\n[ TOP USERS BY TICKET VOLUME ]\n")
    lines.append(f"  {'Username':<20} {'Department':<15} {'Tickets':>8}")
    lines.append(f"  {'-'*20} {'-'*15} {'-'*8}")
    for row in top_users:
        lines.append(f"  {row[0]:<20} {row[1]:<15} {row[2]:>8}")

    lines.append("\n[ RECOMMENDED ACTIONS ]\n")
    if orphaned_tickets:
        lines.append("  1. Review orphaned tickets — re-assign to valid users or close.")
    if orphaned_comments:
        lines.append("  2. Delete or archive orphaned comments from removed tickets.")
    if orphaned_assets:
        lines.append("  3. Re-assign orphaned assets to active users or mark as unassigned.")
    if total_issues == 0:
        lines.append("  No integrity issues found. Database is clean.")

    lines.append("\n" + "=" * 65)
    lines.append("  END OF REPORT — Data Integrity Dashboard")
    lines.append("=" * 65)

    report_text = "\n".join(lines)

    with open(output_file, "w") as f:
        f.write(report_text)

    return report_text


def main():
    print("\n" + "=" * 65)
    print("   DATA INTEGRITY & REPORTING DASHBOARD — by Vamshi Vadde")
    print("=" * 65 + "\n")

    # Connect to SQLite
    conn = sqlite3.connect(DB_FILE)
    print(f"[+] Connected to database: {DB_FILE}")

    # Setup
    create_database(conn)
    seed_data(conn)

    # Generate report
    print("\n[*] Running integrity checks and generating report...\n")
    report = generate_report(conn, "integrity_report.txt")

    print(report)
    print("\n[✓] Report saved to: integrity_report.txt\n")

    conn.close()


if __name__ == "__main__":
    main()
