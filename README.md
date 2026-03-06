# Data Integrity & Reporting Dashboard

**Author:** Vamshi Vadde  
**Tech Stack:** Python 3 · SQLite · SQL (MySQL/PostgreSQL compatible)  
**Purpose:** L2 Application Support — Backend Data Validation Tool

---

## What This Project Does

Simulates a real IT Support ticket database and runs SQL integrity checks to detect:
- Orphaned tickets (referencing deleted users)
- Orphaned comments (referencing deleted tickets)
- Orphaned assets (assigned to non-existent users)

Generates a full operational summary report — aligned with L2-level production data verification.

---

## How to Run

```bash
# Clone the repo
git clone https://github.com/vamshi031299/sql-data-integrity-dashboard
cd sql-data-integrity-dashboard

# Run (Python 3 — no extra installs needed, uses built-in SQLite)
python3 dashboard.py
```

This will:
1. Create a local SQLite database (`support_db.sqlite`)
2. Seed it with realistic IT support ticket data (including intentional integrity issues)
3. Run LEFT JOIN queries to detect all orphaned/broken records
4. Print + save a full `integrity_report.txt`

---

## Key SQL Queries Used

```sql
-- Detect orphaned tickets (no matching user)
SELECT t.ticket_id, t.user_id, t.title, t.status
FROM tickets t
LEFT JOIN users u ON t.user_id = u.user_id
WHERE u.user_id IS NULL;

-- Ticket summary grouped by priority
SELECT priority, COUNT(*) AS total,
       SUM(CASE WHEN status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS resolved
FROM tickets
GROUP BY priority
ORDER BY priority;
```

---

## Sample Output

```
=================================================================
      DATA INTEGRITY & REPORTING DASHBOARD
      IT Support Ticket System — Validation Report
=================================================================

[ DATA INTEGRITY STATUS: ⚠️  6 ISSUES FOUND ]

  Orphaned Tickets   (no matching user)   : 2
  Orphaned Comments  (no matching ticket) : 2
  Orphaned Assets    (no matching user)   : 2

[ TICKET SUMMARY BY PRIORITY ]

  Priority   Total   Resolved     Open
  ---------- ------  ----------  ------
  P1              2          1       1
  P2              3          2       1
  ...
```

---

## Skills Demonstrated
- SQL — LEFT JOIN, GROUP BY, CASE WHEN, subqueries
- Relational database design (foreign keys, referential integrity)
- Data validation and anomaly detection
- Report generation for operational dashboards
- L2 support data verification workflows

---

*Built as a hands-on technical project to demonstrate SQL and application support competencies.*
