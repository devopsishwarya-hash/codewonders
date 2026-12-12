"""
================================================================================
MODULE: database/tidb_repository.py
PURPOSE:
    Implements the RequestRepository interface for TiDB Cloud (MySQL-compatible
    cloud database) using the PyMySQL driver with mandatory TLS/SSL encryption.

WHY THIS FILE EXISTS:
    When deployed on Render, the application cannot store permanent records on
    Render's temporary disk because Render restarts wipe local files. TiDB Cloud
    keeps all campus service requests safely stored in the cloud across restarts,
    browser refreshes, and new deployments.

SECURITY PRACTICES DEMONSTRATED:
    1. Credentials come ONLY from environment variables (never hardcoded).
    2. All SQL queries use '%s' parameterization (no string concatenation).
    3. Encrypted SSL/TLS connection is used (with certifi CA bundle fallback).
    4. Error messages NEVER expose the database password.
================================================================================
"""

from pathlib import Path
from typing import Any, Optional
import certifi
import pymysql
import pymysql.cursors

from config.settings import AppSettings, VALID_CATEGORIES
from database.repository_interface import RequestRepository, RequestRepositoryError
from database.sqlite_repository import parse_request_id_search
from models.service_request import ServiceRequest, utc_now_iso


def build_tidb_ssl_options(app_settings: AppSettings) -> dict[str, Any]:
    """
    PURPOSE:
        Build the SSL/TLS configuration dictionary required by PyMySQL to connect
        securely to TiDB Cloud.

    INPUT:
        app_settings: Loaded AppSettings object.

    OUTPUT:
        A dictionary suitable for pymysql.connect(..., ssl=...).
    """
    if not app_settings.tidb_ssl_verify_cert:
        # Only used if a user explicitly turns off certificate verification.
        return {"verify_mode": False}

    if app_settings.tidb_ssl_ca:
        ca_path = Path(app_settings.tidb_ssl_ca)
        if not ca_path.exists():
            raise RequestRepositoryError(
                f"Configured TIDB_SSL_CA certificate file was not found: '{ca_path}'."
            )
        return {"ca": str(ca_path)}

    # Default: use the trusted CA certificate bundle provided by certifi,
    # which includes Let's Encrypt / ISRG Root X1 used by TiDB Cloud Serverless.
    return {"ca": certifi.where()}


class TiDBRepository(RequestRepository):
    """
    PURPOSE:
        Concrete Data Access Layer (Layer 3) for TiDB Cloud (MySQL-compatible).

    WHERE IT IS USED:
        Created by database/connection.py when DB_BACKEND="tidb".
    """

    def __init__(self, app_settings: AppSettings) -> None:
        """Validate required TiDB configuration and store connection settings."""
        self.settings = app_settings
        missing = []
        if not self.settings.tidb_host:
            missing.append("TIDB_HOST")
        if not self.settings.tidb_user:
            missing.append("TIDB_USER")
        if not self.settings.tidb_password:
            missing.append("TIDB_PASSWORD")
        if not self.settings.tidb_database:
            missing.append("TIDB_DATABASE")

        if missing:
            raise RequestRepositoryError(
                "TiDB Cloud database selected, but required environment variables are "
                f"missing: {', '.join(missing)}. Check your .env or Render settings."
            )

    def _connect(self, include_database: bool = True) -> pymysql.connections.Connection:
        """
        PURPOSE:
            Open an encrypted PyMySQL connection to TiDB Cloud.

        SECURITY NOTE:
            Any connection error is re-raised with host/database context only—never
            printing or logging tidb_password.
        """
        ssl_options = build_tidb_ssl_options(self.settings)
        connect_kwargs: dict[str, Any] = {
            "host": self.settings.tidb_host,
            "port": self.settings.tidb_port,
            "user": self.settings.tidb_user,
            "password": self.settings.tidb_password,
            "charset": "utf8mb4",
            "cursorclass": pymysql.cursors.DictCursor,
            "connect_timeout": 10,
            "read_timeout": 15,
            "write_timeout": 15,
            "ssl": ssl_options,
            "autocommit": False,
        }
        if include_database:
            connect_kwargs["database"] = self.settings.tidb_database

        try:
            return pymysql.connect(**connect_kwargs)
        except pymysql.MySQLError as exc:
            raise RequestRepositoryError(
                f"Could not connect to TiDB Cloud host '{self.settings.tidb_host}' "
                f"(database '{self.settings.tidb_database}'): {exc}"
            ) from exc

    def initialize_schema(self) -> None:
        """
        PURPOSE:
            Ensure the target database, categories table, service_requests table,
            and default categories exist in TiDB Cloud.
        """
        conn = self._connect(include_database=False)
        try:
            with conn.cursor() as cursor:
                # Safely quote identifier after validating basic characters
                db_name = self.settings.tidb_database.replace("`", "")
                cursor.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
                cursor.execute(f"USE `{db_name}`")
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS categories (
                        id BIGINT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100) NOT NULL UNIQUE,
                        description VARCHAR(255) NOT NULL DEFAULT ''
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                    """
                )
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS service_requests (
                        id BIGINT AUTO_INCREMENT PRIMARY KEY,
                        title VARCHAR(200) NOT NULL,
                        description TEXT NOT NULL,
                        category_id BIGINT NOT NULL,
                        priority ENUM('Low', 'Medium', 'High', 'Critical') NOT NULL DEFAULT 'Medium',
                        status ENUM('Open', 'In Progress', 'Resolved', 'Closed') NOT NULL DEFAULT 'Open',
                        requester_name VARCHAR(120) NOT NULL,
                        contact_information VARCHAR(150) NOT NULL DEFAULT '',
                        created_at DATETIME NOT NULL,
                        updated_at DATETIME NOT NULL,
                        INDEX idx_sr_status (status),
                        INDEX idx_sr_priority (priority),
                        INDEX idx_sr_category_id (category_id),
                        INDEX idx_sr_created_at (created_at),
                        CONSTRAINT fk_service_requests_category
                            FOREIGN KEY (category_id) REFERENCES categories(id)
                            ON UPDATE CASCADE
                            ON DELETE RESTRICT
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                    """
                )
                for cat_name in VALID_CATEGORIES:
                    cursor.execute(
                        "INSERT IGNORE INTO categories (name) VALUES (%s)",
                        (cat_name,),
                    )
            conn.commit()
        except pymysql.MySQLError as exc:
            conn.rollback()
            raise RequestRepositoryError(
                f"Failed to initialize TiDB Cloud schema: {exc}"
            ) from exc
        finally:
            conn.close()

    def health_check(self) -> bool:
        """Verify TiDB Cloud connectivity using a lightweight SELECT 1 query."""
        try:
            conn = self._connect()
            try:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    return cursor.fetchone() is not None
            finally:
                conn.close()
        except (pymysql.MySQLError, RequestRepositoryError):
            return False

    def _get_category_id(self, cursor: Any, category_name: str) -> int:
        """Look up the foreign key ID for a given category name."""
        cursor.execute(
            "SELECT id FROM categories WHERE name = %s",
            (category_name,),
        )
        row = cursor.fetchone()
        if row is None:
            raise RequestRepositoryError(
                f"Category '{category_name}' was not found in TiDB categories table."
            )
        return int(row["id"])

    def create_request(self, request: ServiceRequest) -> ServiceRequest:
        """Insert a new service request into TiDB Cloud using parameterized SQL."""
        now_str = utc_now_iso()
        created_at = request.created_at or now_str
        updated_at = request.updated_at or now_str

        conn = self._connect()
        try:
            with conn.cursor() as cursor:
                category_id = self._get_category_id(cursor, request.category)
                cursor.execute(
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
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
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
                new_id = int(cursor.lastrowid)
            conn.commit()
        except pymysql.MySQLError as exc:
            conn.rollback()
            raise RequestRepositoryError(
                f"Could not save service request to TiDB Cloud: {exc}"
            ) from exc
        finally:
            conn.close()

        saved = self.get_request_by_id(new_id)
        if saved is None:
            raise RequestRepositoryError("Request was inserted in TiDB but not found.")
        return saved

    def get_request_by_id(self, request_id: int) -> Optional[ServiceRequest]:
        """Fetch a single service request by ID using an INNER JOIN on categories."""
        conn = self._connect()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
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
                    WHERE sr.id = %s
                    """,
                    (request_id,),
                )
                row = cursor.fetchone()
                return ServiceRequest.from_row(row) if row else None
        except pymysql.MySQLError as exc:
            raise RequestRepositoryError(
                f"Failed to read request #{request_id} from TiDB Cloud: {exc}"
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
        """Query TiDB Cloud service requests with parameterized WHERE and ORDER BY."""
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
                    "(sr.id = %s OR LOWER(sr.title) LIKE %s OR LOWER(sr.requester_name) LIKE %s)"
                )
                params.extend([parsed_id, like_pattern, like_pattern])
            else:
                conditions.append(
                    "(LOWER(sr.title) LIKE %s OR LOWER(sr.description) LIKE %s OR LOWER(sr.requester_name) LIKE %s)"
                )
                params.extend([like_pattern, like_pattern, like_pattern])

        if category and category != "All":
            conditions.append("c.name = %s")
            params.append(category)

        if status and status != "All":
            conditions.append("sr.status = %s")
            params.append(status)

        if priority and priority != "All":
            conditions.append("sr.priority = %s")
            params.append(priority)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY sr.created_at DESC, sr.id DESC"

        if limit is not None and limit > 0:
            query += " LIMIT %s"
            params.append(int(limit))

        conn = self._connect()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                rows = cursor.fetchall()
                return [ServiceRequest.from_row(row) for row in rows]
        except pymysql.MySQLError as exc:
            raise RequestRepositoryError(
                f"Failed to query service requests from TiDB Cloud: {exc}"
            ) from exc
        finally:
            conn.close()

    def update_request(self, request: ServiceRequest) -> Optional[ServiceRequest]:
        """Update an existing service request in TiDB Cloud."""
        if request.id is None:
            raise RequestRepositoryError("Cannot update a request that has no ID.")

        updated_at = utc_now_iso()
        conn = self._connect()
        try:
            with conn.cursor() as cursor:
                category_id = self._get_category_id(cursor, request.category)
                cursor.execute(
                    """
                    UPDATE service_requests
                    SET
                        title = %s,
                        description = %s,
                        category_id = %s,
                        priority = %s,
                        status = %s,
                        requester_name = %s,
                        contact_information = %s,
                        updated_at = %s
                    WHERE id = %s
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
                affected = cursor.rowcount
            conn.commit()
            if affected == 0:
                return None
        except pymysql.MySQLError as exc:
            conn.rollback()
            raise RequestRepositoryError(
                f"Could not update request #{request.id} in TiDB Cloud: {exc}"
            ) from exc
        finally:
            conn.close()

        return self.get_request_by_id(request.id)

    def delete_request(self, request_id: int) -> bool:
        """Delete a service request by ID from TiDB Cloud."""
        conn = self._connect()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM service_requests WHERE id = %s",
                    (request_id,),
                )
                affected = cursor.rowcount
            conn.commit()
            return affected > 0
        except pymysql.MySQLError as exc:
            conn.rollback()
            raise RequestRepositoryError(
                f"Could not delete request #{request_id} from TiDB Cloud: {exc}"
            ) from exc
        finally:
            conn.close()

    def count_all(self) -> int:
        """Count total rows in service_requests in TiDB Cloud."""
        conn = self._connect()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) AS total FROM service_requests")
                row = cursor.fetchone()
                return int(row["total"]) if row else 0
        except pymysql.MySQLError as exc:
            raise RequestRepositoryError(
                f"Could not count service requests in TiDB Cloud: {exc}"
            ) from exc
        finally:
            conn.close()

