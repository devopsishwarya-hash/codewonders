# System Architecture Guide

## 1. High-Level Request Flow

The application follows a **Three-Layer Architecture** so beginners can clearly see where User Interface code ends, where Business Rules live, and where Database SQL runs:

```text
+-------------------------------------------------------------------+
| LAYER 1: Presentation Layer (ui/)                                 |
| - Flet controls, layouts, forms, tables, dialogs, notifications   |
| - Captures user clicks/inputs & displays validation/error banners |
+---------------------------------+---------------------------------+
                                  | calls Python methods
                                  v
+-------------------------------------------------------------------+
| LAYER 2: Business Logic Layer (services/ & models/)               |
| - ServiceRequest dataclass model                                  |
| - Field validation (ValidationError), sorting, FIFO Queue, Stack  |
| - Dashboard metric aggregation (dictionaries & list traversal)    |
+---------------------------------+---------------------------------+
                                  | calls RequestRepository interface
                                  v
+-------------------------------------------------------------------+
| LAYER 3: Data Access Layer (database/)                            |
| - RequestRepository abstract contract (repository_interface.py)   |
| - SQLiteRepository (Local Windows dev) OR TiDBRepository (Cloud)  |
| - Parameterized SQL queries, JOINs, transactions, error wrapping  |
+-------------------------------------------------------------------+
```

## 2. How Flet Runs in the Browser

In Flet (`1.1.4`), **Python always runs on the server**, not inside the user's web browser:
- Locally (`python app.py` or `uvicorn app:app`), your Windows machine acts as the server.
- In production (Render), Render's Linux server runs `uvicorn app:app --host 0.0.0.0 --port $PORT`.
- The user's browser connects over HTTP and WebSockets to render the Flet UI.
- **Security benefit**: Database credentials (`TIDB_HOST`, `TIDB_USER`, `TIDB_PASSWORD`) stay strictly on the server and are never sent to the browser.

## 3. Why the Repository Pattern Matters (Local First, Cloud Ready)

Instead of writing SQL inside `ui/dashboard.py` or duplicating `services/request_service.py` for SQLite and TiDB:
1. `database/repository_interface.py` defines the exact methods any database must provide (`create_request`, `get_request_by_id`, `list_requests`, `update_request`, `delete_request`, `count_all`).
2. `database/sqlite_repository.py` implements those methods using Python's built-in `sqlite3`.
3. `database/tidb_repository.py` implements the exact same methods using `PyMySQL` + TLS/SSL.
4. `database/connection.py` checks `DB_BACKEND` in `config/settings.py` and returns the chosen implementation.

## 4. Preparing for Reserve Days (Future Login)

The architecture is ready for authentication without major rewrites:
- Add a `users` table in `schema_sqlite.sql` and `schema_tidb.sql`, plus an optional `user_id` foreign key on `service_requests`.
- Add `services/auth_service.py` using a proven password hashing library (such as `argon2-cffi` or `bcrypt`).
- Store the logged-in `user_id` inside Flet's server-side `page.session.store` and filter `list_requests(user_id=...)`.

