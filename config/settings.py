"""
================================================================================
MODULE: config/settings.py
PURPOSE:
    Central configuration hub for the Campus Service Request & Helpdesk
    Management System. It loads settings from environment variables (or a
    local .env file) and stores shared application constants such as valid
    categories, priorities, and statuses.

WHY THIS FILE EXISTS:
    1. Security: Real database passwords and host addresses should NEVER be
       hardcoded inside Python source files. Storing them in environment
       variables keeps secrets safe when sharing code on GitHub.
    2. Flexibility: By changing a single setting (DB_BACKEND="sqlite" vs
       DB_BACKEND="tidb"), the same application runs locally on a student laptop
       or in the cloud on Render + TiDB Cloud.
    3. Single Source of Truth: Defining valid categories, priorities, and
       statuses in one place prevents spelling mistakes across the UI,
       validation logic, and database layer.

WHERE IT IS USED:
    Imported by database/connection.py, models/service_request.py,
    services/, ui/, and app.py.
================================================================================
"""

from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv

# ------------------------------------------------------------------------------
# Locate the root directory of the project (C:\CodeWonders\CampusHelpdesk)
# Path(__file__) is config/settings.py -> .parent is config/ -> .parent is root.
# ------------------------------------------------------------------------------
BASE_DIR: Path = Path(__file__).resolve().parent.parent

# Load key-value pairs from ".env" if that file exists in the project root.
# If we are running on Render (cloud hosting), Render injects environment
# variables directly into the operating system, so load_dotenv() safely
# leaves existing OS environment variables untouched.
load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)


# ------------------------------------------------------------------------------
# Domain Constants (Allowed Values)
# Using tuples instead of lists because these options are fixed constants
# that should not be accidentally modified while the program is running.
# ------------------------------------------------------------------------------
VALID_CATEGORIES: tuple[str, ...] = (
    "IT Support",
    "Computer/Laboratory",
    "Electrical",
    "Maintenance",
    "Housekeeping",
    "Classroom Equipment",
    "Other",
)

VALID_PRIORITIES: tuple[str, ...] = (
    "Low",
    "Medium",
    "High",
    "Critical",
)

VALID_STATUSES: tuple[str, ...] = (
    "Open",
    "In Progress",
    "Resolved",
    "Closed",
)

# Dictionary mapping each priority to a numeric rank for sorting (DSA concept:
# Dictionary / Hash Map lookup in O(1) average time).
PRIORITY_RANK: dict[str, int] = {
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Critical": 4,
}


@dataclass(frozen=True)
class AppSettings:
    """
    PURPOSE:
        Immutable container holding all runtime configuration values.

    OOP CONCEPT:
        A Python @dataclass(frozen=True) automatically creates __init__,
        __repr__, and prevents accidental changes to settings at runtime.
    """

    app_name: str
    app_env: str
    host: str
    port: int
    db_backend: str

    # Local SQLite database file path
    sqlite_db_path: Path

    # Cloud TiDB / MySQL connection details
    tidb_host: str
    tidb_port: int
    tidb_user: str
    tidb_password: str
    tidb_database: str
    tidb_ssl_ca: str
    tidb_ssl_verify_cert: bool

    def is_cloud_database(self) -> bool:
        """Return True when configured to use TiDB Cloud instead of SQLite."""
        return self.db_backend.strip().lower() == "tidb"

    def get_safe_summary(self) -> dict[str, str]:
        """
        PURPOSE:
            Return a dictionary of configuration details safe to print in logs
            or show in an About/System Status screen.

        SECURITY NOTE:
            Passwords are ALWAYS masked so secrets never leak into log files.
        """
        if self.is_cloud_database():
            return {
                "app_name": self.app_name,
                "environment": self.app_env,
                "database_backend": "TiDB Cloud (MySQL-compatible)",
                "tidb_host": self.tidb_host or "(not set)",
                "tidb_port": str(self.tidb_port),
                "tidb_user": self.tidb_user or "(not set)",
                "tidb_password": "********" if self.tidb_password else "(not set)",
                "tidb_database": self.tidb_database or "(not set)",
            }
        return {
            "app_name": self.app_name,
            "environment": self.app_env,
            "database_backend": "SQLite (Local Development)",
            "sqlite_db_path": str(self.sqlite_db_path),
        }


def load_settings() -> AppSettings:
    """
    PURPOSE:
        Read environment variables and build a validated AppSettings object.

    INPUT:
        Reads from OS environment variables (loaded from .env locally or
        Render dashboard in production).

    OUTPUT:
        An AppSettings instance ready for use across the application.
    """
    raw_sqlite_path = os.getenv("SQLITE_DB_PATH", "data/campus_helpdesk.db")
    sqlite_path = Path(raw_sqlite_path)
    if not sqlite_path.is_absolute():
        sqlite_path = BASE_DIR / sqlite_path

    # Render automatically provides a PORT environment variable in the cloud.
    raw_port = os.getenv("PORT", "8000").strip()
    try:
        port = int(raw_port)
    except ValueError:
        port = 8000

    raw_tidb_port = os.getenv("TIDB_PORT", "4000").strip()
    try:
        tidb_port = int(raw_tidb_port)
    except ValueError:
        tidb_port = 4000

    verify_ssl_raw = os.getenv("TIDB_SSL_VERIFY_CERT", "true").strip().lower()
    verify_ssl = verify_ssl_raw in {"1", "true", "yes", "on"}

    db_backend = os.getenv("DB_BACKEND", "sqlite").strip().lower()
    if db_backend not in {"sqlite", "tidb"}:
        db_backend = "sqlite"

    return AppSettings(
        app_name=os.getenv("APP_NAME", "CodeWonders Campus Helpdesk"),
        app_env=os.getenv("APP_ENV", "development"),
        host=os.getenv("HOST", "0.0.0.0" if os.getenv("RENDER") else "127.0.0.1"),
        port=port,
        db_backend=db_backend,
        sqlite_db_path=sqlite_path,
        tidb_host=os.getenv("TIDB_HOST", "").strip(),
        tidb_port=tidb_port,
        tidb_user=os.getenv("TIDB_USER", "").strip(),
        tidb_password=os.getenv("TIDB_PASSWORD", ""),
        tidb_database=os.getenv("TIDB_DATABASE", "campus_helpdesk").strip(),
        tidb_ssl_ca=os.getenv("TIDB_SSL_CA", "").strip(),
        tidb_ssl_verify_cert=verify_ssl,
    )


# Create a default settings instance that modules can import directly.
settings: AppSettings = load_settings()

