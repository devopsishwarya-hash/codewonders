# Database & SQL Learning Guide

## 1. Plain-English Database Concepts

- **Database**: An organized digital filing cabinet that stores information permanently so it is still there when you refresh the browser or restart the computer.
- **Table**: Like a spreadsheet tab inside the database. Our application uses two tables: `categories` and `service_requests`.
- **Record (Row)**: One single entry in a table—for example, one campus helpdesk ticket (`REQ-0001`).
- **Field (Column)**: One attribute of a record—for example, `title`, `priority`, or `status`.
- **Primary Key (`id`)**: A unique ID number assigned automatically to every row so no two records can ever be confused.
- **Foreign Key (`category_id`)**: A column in `service_requests` that points to `categories.id`. This guarantees every ticket belongs to a real, valid campus category.

## 2. Why Two Tables (`categories` + `service_requests`)?

Storing categories in a dedicated `categories` table teaches **relational database design**:
- Prevents typos (e.g., `"IT Support"` vs `"it suport"`).
- Lets us demonstrate a real SQL `INNER JOIN` when fetching tickets:

```sql
SELECT
    sr.id,
    sr.title,
    c.name AS category,
    sr.priority,
    sr.status
FROM service_requests AS sr
INNER JOIN categories AS c ON sr.category_id = c.id
WHERE sr.status = ?
ORDER BY sr.created_at DESC;
```

## 3. SQL CRUD Operations Used in This Project

| Action | SQL Command | Where in Code |
|---|---|---|
| Create Tables | `CREATE TABLE IF NOT EXISTS ...` | `schema_sqlite.sql`, `schema_tidb.sql` |
| Create (Insert) | `INSERT INTO service_requests (...) VALUES (...)` | `create_request()` |
| Read (Query) | `SELECT ... INNER JOIN ... WHERE ... ORDER BY ...` | `get_request_by_id()`, `list_requests()` |
| Update | `UPDATE service_requests SET ... WHERE id = ?` | `update_request()` |
| Delete | `DELETE FROM service_requests WHERE id = ?` | `delete_request()` |

## 4. Security: Parameterized Queries (Preventing SQL Injection)

Never build SQL by gluing user text directly into a string (such as `f"WHERE title = '{user_input}'"`). Always pass user values separately as query parameters (`?` in SQLite, `%s` in PyMySQL/TiDB) so the database engine treats input strictly as data, never executable SQL commands.

## 5. Local SQLite vs Cloud TiDB Cloud

- **Local (`DB_BACKEND=sqlite`)**: Data is saved to `C:\CodeWonders\CampusHelpdesk\data\campus_helpdesk.db`. No internet or cloud account needed.
- **Cloud (`DB_BACKEND=tidb`)**: Data is saved in TiDB Cloud over an encrypted TLS/SSL connection (`port 4000`, verified with `certifi` or a downloaded CA `.pem` file).

