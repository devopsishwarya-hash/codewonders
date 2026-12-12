"""
================================================================================
MODULE: database/sqlite_repository.py
PURPOSE:
    Implements the RequestRepository interface using SQLite (Python's built-in
    file-based relational database).

WHY THIS FILE EXISTS:
    SQLite lets students and trainers run the full Campus Helpdesk application
    locally on Windows without needing internet access, a cloud account, or
    database passwords. All data is saved persistently inside a single local
    file (for example: data/campus_helpdesk.db).

SQL CONCEPTS DEMONSTRATED:
    - Parameterized queries using '?' placeholders to prevent SQL Injection.
    - INNER JOIN to combine service_requests with the categories lookup table.
    - WHERE filtering and LIKE pattern matching.
    - ORDER BY sorting (newest requests first).
    - Transactions (commit on success, rollback on error).
================================================================================
"""

from pathlib import Path
import re
import sqlite3
from typing import Any, Optional

from config.settings import BASE_DIR, VALID_CATEGORIES
from database.repository_interface import RequestRepository, RequestRepositoryError
from models.service_request import ServiceRequest, utc_now_iso


def parse_request_id_search(text: str) -> Optional[int]:
    """
    PURPOSE:
        Extract a numeric request ID if the user typed '3', 'REQ-3', or
        'REQ-0003' into the search box.

    INPUT:
        text: Raw search text entered by the user.

    OUTPUT:
        Integer ID if the text represents a request ID, otherwise None.
    """
    cleaned = text.strip().upper()
    if not cleaned:
        return None
    if cleaned.isdigit():
        return int(cleaned)
    match = re.fullmatch(r"REQ-0*(\d+)", cleaned)
    if match:
        return int(match.group(1))
    return None


class SQLiteRepository(RequestRepository):
    """
    PURPOSE:
        Concrete Data Access Layer (Layer 3) for local SQLite storage.

    WHERE IT IS USED:
        Created by database/connection.py when DB_BACKEND="sqlite".
    """

    def __init__(self, db_path: Path) -> None:
        """Store the SQLite file path and ensure its parent folder exists."""
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._schema_file = BASE_DIR / "database" / "schema_sqlite.sql"

    def _connect(self) -> sqlite3.Connection:
        """
        PURPOSE:
            Open a new SQLite connection configured for dictionary-like row access
            and foreign-key enforcement.
        """
        try:
            conn = sqlite3.connect(self.db_path, timeout=10.0)
            # sqlite3.Row lets us read columns by name (row["title"]) like a dict.
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            return conn
        except sqlite3.Error as exc:
            raise RequestRepositoryError(
                f"Could not open local SQLite database at '{self.db_path}': {exc}"
            ) from exc

    def initialize_schema(self) -> None:
        """
        PURPOSE:
            Execute database/schema_sqlite.sql so tables and default categories
            exist before the user creates or views any requests.
        """
        try:
            if self._schema_file.exists():
                sql_script = self._schema_file.read_text(encoding="utf-8")
            else:
                # Fallback safety if schema file is moved during tests
                sql_script = """
                PRAGMA foreign_keys = ON;
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    description TEXT NOT NULL DEFAULT ''
                );
                CREATE TABLE IF NOT EXISTS service_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category_id INTEGER NOT NULL,
                    priority TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Open',
                    requester_name TEXT NOT NULL,
                    contact_information TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (category_id) REFERENCES categories(id)
                );
                """
            with self._connect() as conn:
                conn.executescript(sql_script)
                for cat_name in VALID_CATEGORIES:
                    conn.execute(
                        "INSERT OR IGNORE INTO categories (name) VALUES (?)",
                        (cat_name,),
                    )
                conn.commit()
        except sqlite3.Error as exc:
            raise RequestRepositoryError(
                f"Failed to initialize SQLite database schema: {exc}"
            ) from exc

    def health_check(self) -> bool:
        """Run a minimal SELECT 1 query to verify the SQLite database responds."""
        try:
            with self._connect() as conn:
                cursor = conn.execute("SELECT 1")
                return cursor.fetchone() is not None
        except (sqlite3.Error, RequestRepositoryError):
            return False

    def _get_category_id(self, conn: sqlite3.Connection, category_name: str) -> int:
        """
        PURPOSE:
            Resolve a category name (e.g., 'IT Support') to its numeric
            foreign key ID in the categories table.
        """
        row = conn.execute(
            "SELECT id FROM categories WHERE name = ?",
            (category_name,),
        ).fetchone()
        if row is None:
            raise RequestRepositoryError(
                f"Category '{category_name}' was not found in the categories table."
            )
        return int(row["id"])

    def create_request(self, request: ServiceRequest) -> ServiceRequest:
        """
        SQL OPERATION:
            INSERT INTO service_requests (...) VALUES (?, ?, ...)
        INPUT:
            request: Validated ServiceRequest instance (id is ignored/None).
        OUTPUT:
            Saved ServiceRequest with its newly generated database id.
        """
        now_str = utc_now_iso()
        created_at = request.created_at or now_str
        updated_at = request.updated_at or now_str

        conn = self._connect()
        try:
            category_id = self._get_category_id(conn, request.category)
            cursor = conn.execute(
                """
                INSERT INTO service_requests (
                    title,
                    description,
                    category_id,
                    priority,
                    status,
                    requester_name,
                    contact_information,
                    created_at,
                    updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    request.title,
                    request.description,
                    category_id,
                    request.priority,
                    request.status,
                    request.requester_name,
                    request.contact_information,
                    created_at,
                    updated_at,
                ),
            )
            conn.commit()
            new_id = int(cursor.lastrowid)
        except sqlite3.Error as exc:
            conn.rollback()
            raise RequestRepositoryError(
                f"Could not save new service request to SQLite: {exc}"
            ) from exc
        finally:
            conn.close()

        saved = self.get_request_by_id(new_id)
        if saved is None:
            raise RequestRepositoryError("Request was inserted but could not be reloaded.")
        return saved

    def get_request_by_id(self, request_id: int) -> Optional[ServiceRequest]:
        """
        SQL OPERATION:
            SELECT ... FROM service_requests INNER JOIN categories WHERE id = ?
        """
        conn = self._connect()
        try:
            row = conn.execute(
                """
                SELECT
                    sr.id,
                    sr.title,
                    sr.description,
                    c.name AS category,
                    sr.priority,
                    sr.status,
                    sr.requester_name,
                    sr.contact_information,
                    sr.created_at,
                    sr.updated_at
                FROM service_requests AS sr
                INNER JOIN categories AS c ON sr.category_id = c.id
                WHERE sr.id = ?
                """,
                (request_id,),
            ).fetchone()
            if row is None:
                return None
            return ServiceRequest.from_row(dict(row))
        except sqlite3.Error as exc:
            raise RequestRepositoryError(
                f"Failed to read request #{request_id} from SQLite: {exc}"
            ) from exc
        finally:
            conn.close()

    def list_requests(
        self,
        search_text: str = "",
        category: str = "All",
        status: str = "All",
        priority: str = "All",
        limit: Optional[int] = None,
    ) -> list[ServiceRequest]:
        """
        SQL OPERATION:
            Parameterized SELECT with JOIN, optional WHERE filters, and ORDER BY.

        WHY WE FILTER IN SQL INSTEAD OF PYTHON:
            As a database grows to thousands of campus tickets, asking SQLite/TiDB
            to filter rows with WHERE + INDEXES is much faster and uses far less
            memory than loading every row into a Python list first.
        """
        query = """
            SELECT
                sr.id,
                sr.title,
                sr.description,
                c.name AS category,
                sr.priority,
                sr.status,
                sr.requester_name,
                sr.contact_information,
                sr.created_at,
                sr.updated_at
            FROM service_requests AS sr
            INNER JOIN categories AS c ON sr.category_id = c.id
        """
        conditions: list[str] = []
        params: list[Any] = []

        cleaned_search = search_text.strip()
        if cleaned_search:
            parsed_id = parse_request_id_search(cleaned_search)
            like_pattern = f"%{cleaned_search.lower()}%"
            if parsed_id is not None:
                conditions.append(
                    "(sr.id = ? OR LOWER(sr.title) LIKE ? OR LOWER(sr.requester_name) LIKE ?)"
                )
                params.extend([parsed_id, like_pattern, like_pattern])
            else:
                conditions.append(
                    "(LOWER(sr.title) LIKE ? OR LOWER(sr.description) LIKE ? OR LOWER(sr.requester_name) LIKE ?)"
                )
                params.extend([like_pattern, like_pattern, like_pattern])

        if category and category != "All":
            conditions.append("c.name = ?")
            params.append(category)

        if status and status != "All":
            conditions.append("sr.status = ?")
            params.append(status)

        if priority and priority != "All":
            conditions.append("sr.priority = ?")
            params.append(priority)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY sr.created_at DESC, sr.id DESC"

        if limit is not None and limit > 0:
            query += " LIMIT ?"
            params.append(int(limit))

        conn = self._connect()
        try:
            rows = conn.execute(query, params).fetchall()
            # Convert each database row into a clean ServiceRequest Python object.
            return [ServiceRequest.from_row(dict(row)) for row in rows]
        except sqlite3.Error as exc:
            raise RequestRepositoryError(
                f"Failed to query service requests from SQLite: {exc}"
            ) from exc
        finally:
            conn.close()

    def update_request(self, request: ServiceRequest) -> Optional[ServiceRequest]:
        """
        SQL OPERATION:
            UPDATE service_requests SET ... WHERE id = ?
        """
        if request.id is None:
            raise RequestRepositoryError("Cannot update a request that has no ID.")

        updated_at = utc_now_iso()
        conn = self._connect()
        try:
            category_id = self._get_category_id(conn, request.category)
            cursor = conn.execute(
                """
                UPDATE service_requests
                SET
                    title = ?,
                    description = ?,
                    category_id = ?,
                    priority = ?,
                    status = ?,
                    requester_name = ?,
                    contact_information = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    request.title,
                    request.description,
                    category_id,
                    request.priority,
                    request.status,
                    request.requester_name,
                    request.contact_information,
                    updated_at,
                    request.id,
                ),
            )
            conn.commit()
            if cursor.rowcount == 0:
                return None
        except sqlite3.Error as exc:
            conn.rollback()
            raise RequestRepositoryError(
                f"Could not update request #{request.id} in SQLite: {exc}"
            ) from exc
        finally:
            conn.close()

        return self.get_request_by_id(request.id)

    def delete_request(self, request_id: int) -> bool:
        """
        SQL OPERATION:
            DELETE FROM service_requests WHERE id = ?
        """
        conn = self._connect()
        try:
            cursor = conn.execute(
                "DELETE FROM service_requests WHERE id = ?",
                (request_id,),
            )
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as exc:
            conn.rollback()
            raise RequestRepositoryError(
                f"Could not delete request #{request_id} from SQLite: {exc}"
            ) from exc
        finally:
            conn.close()

    def count_all(self) -> int:
        """Return total row count from service_requests."""
        conn = self._connect()
        try:
            row = conn.execute("SELECT COUNT(*) AS total FROM service_requests").fetchone()
            return int(row["total"]) if row is not None else 0
        except sqlite3.Error as exc:
            raise RequestRepositoryError(
                f"Could not count service requests in SQLite: {exc}"
            ) from exc
        finally:
            conn.close()

