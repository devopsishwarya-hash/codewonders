"""
================================================================================
MODULE: database/repository_interface.py
PURPOSE:
    Defines the abstract contract (interface) that ANY database repository
    (SQLite for local use OR TiDB Cloud for production) must implement.

WHY THIS FILE EXISTS:
    Our Business Logic Layer (services/) should NOT care whether data is saved
    in a local SQLite file or in TiDB Cloud across the internet. By agreeing on
    one common set of methods (the "Repository Pattern"), we write business logic
    ONCE and can swap databases simply by changing an environment variable.

OOP CONCEPT DEMONSTRATED:
    - Abstract Base Class (ABC) and @abstractmethod.
    - Polymorphism: SQLiteRepository and TiDBRepository share the exact same
      method names, parameters, and return types.
================================================================================
"""

from abc import ABC, abstractmethod
from typing import Optional

from models.service_request import ServiceRequest


class RequestRepositoryError(Exception):
    """
    PURPOSE:
        Custom exception raised when a database operation fails (e.g., bad
        credentials, unreachable cloud database, or constraint violation).

    WHY IT EXISTS:
        Instead of exposing raw SQLite or PyMySQL internal exceptions to the UI,
        the Data Access Layer translates them into a clean, user-friendly
        RequestRepositoryError.
    """


class RequestRepository(ABC):
    """
    PURPOSE:
        Abstract blueprint for all Service Request database operations (CRUD +
        search/filter + database-backed summary aggregations).
    """

    @abstractmethod
    def initialize_schema(self) -> None:
        """Create required tables and seed default categories if missing."""

    @abstractmethod
    def health_check(self) -> bool:
        """Verify that the database connection is alive and responsive."""

    @abstractmethod
    def create_request(self, request: ServiceRequest) -> ServiceRequest:
        """
        Insert a new ServiceRequest into the database and return it with its
        auto-generated numeric ID populated.
        """

    @abstractmethod
    def get_request_by_id(self, request_id: int) -> Optional[ServiceRequest]:
        """Fetch a single ServiceRequest by numeric ID, or None if not found."""

    @abstractmethod
    def list_requests(
        self,
        search_text: str = "",
        category: str = "All",
        status: str = "All",
        priority: str = "All",
        limit: Optional[int] = None,
    ) -> list[ServiceRequest]:
        """
        Query service requests using SQL WHERE + JOIN + ORDER BY filters.
        Supports searching by ID (e.g., '3' or 'REQ-0003') or title/requester.
        """

    @abstractmethod
    def update_request(self, request: ServiceRequest) -> Optional[ServiceRequest]:
        """
        Update an existing ServiceRequest in the database.
        Returns the updated ServiceRequest, or None if no row matched its ID.
        """

    @abstractmethod
    def delete_request(self, request_id: int) -> bool:
        """
        Delete a ServiceRequest by ID.
        Returns True if a row was deleted, False if the ID did not exist.
        """

    @abstractmethod
    def count_all(self) -> int:
        """Return total number of stored service requests."""

