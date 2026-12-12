"""
================================================================================
MODULE: database/connection.py
PURPOSE:
    Factory module that chooses and initializes the correct database repository
    (SQLite for local development OR TiDB Cloud for cloud production) based on
    application settings.

WHY THIS FILE EXISTS:
    The rest of the application simply calls `get_repository()` and receives an
    object matching `RequestRepository`. It does not have to know which database
    engine is active behind the scenes.

DESIGN PATTERN DEMONSTRATED:
    Factory Function Pattern — centralizes object creation based on config.
================================================================================
"""

from config.settings import AppSettings, settings
from database.repository_interface import RequestRepository
from database.sqlite_repository import SQLiteRepository
from database.tidb_repository import TiDBRepository


def get_repository(app_settings: AppSettings = settings) -> RequestRepository:
    """
    PURPOSE:
        Instantiate and return the configured RequestRepository backend.

    INPUT:
        app_settings: AppSettings instance (defaults to global settings).

    OUTPUT:
        SQLiteRepository when DB_BACKEND='sqlite', or TiDBRepository when
        DB_BACKEND='tidb'.
    """
    if app_settings.is_cloud_database():
        return TiDBRepository(app_settings)
    return SQLiteRepository(app_settings.sqlite_db_path)

