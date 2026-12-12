"""
================================================================================
MODULE: services/dashboard_service.py
PURPOSE:
    Calculates live dashboard statistics and summaries (by status, priority,
    and category) directly from real database records.

WHY THIS FILE EXISTS:
    Dashboard numbers must NEVER be hardcoded sample figures. Keeping analytics
    calculations in a dedicated service keeps the UI clean, makes the math easy
    to unit-test, and teaches beginners how Python dictionaries (hash maps) are
    used for real-world data aggregation.

DSA CONCEPTS DEMONSTRATED:
    - List Traversal: Visiting every ServiceRequest record once in a single loop.
    - Dictionary / Hash Map Aggregation: Counting occurrences in O(1) per update.
    - Total Time Complexity: O(n), where n is the number of service requests.
================================================================================
"""

from dataclasses import dataclass

from config.settings import VALID_CATEGORIES, VALID_PRIORITIES, VALID_STATUSES
from database.repository_interface import RequestRepository
from models.service_request import ServiceRequest


@dataclass
class DashboardSummary:
    """
    PURPOSE:
        Structured summary data returned to the Dashboard UI.

    ATTRIBUTES:
        total_requests: Total count of all stored requests.
        open_requests: Count of requests with status 'Open'.
        in_progress_requests: Count of requests with status 'In Progress'.
        resolved_requests: Count of requests with status 'Resolved' (or 'Closed'
            is tracked separately in status_counts; resolved_requests counts 'Resolved').
        high_priority_requests: Count of 'High' + 'Critical' active/total requests.
        critical_requests: Count of 'Critical' requests.
        status_counts: Dictionary mapping each status name -> count.
        priority_counts: Dictionary mapping each priority name -> count.
        category_counts: Dictionary mapping each category name -> count.
        recent_requests: List of the 5 most recent ServiceRequest objects.
    """

    total_requests: int
    open_requests: int
    in_progress_requests: int
    resolved_requests: int
    high_priority_requests: int
    critical_requests: int
    status_counts: dict[str, int]
    priority_counts: dict[str, int]
    category_counts: dict[str, int]
    recent_requests: list[ServiceRequest]


class DashboardService:
    """
    PURPOSE:
        Computes real-time Helpdesk metrics from the database repository.
    """

    def __init__(self, repository: RequestRepository) -> None:
        """Receive a RequestRepository (SQLite or TiDB) via dependency injection."""
        self.repository = repository

    def get_summary(self, recent_limit: int = 5) -> DashboardSummary:
        """
        PURPOSE:
            Fetch records from the database and aggregate summary metrics.

        INPUT:
            recent_limit: Number of newest requests to include for the dashboard.

        OUTPUT:
            A populated DashboardSummary object.

        DSA CONCEPT:
            Single-pass list traversal + Dictionary (Hash Map) counting.
            Time complexity: O(n) where n = total requests.
        """
        # Fetch all requests ordered newest-first from the database.
        all_requests: list[ServiceRequest] = self.repository.list_requests()

        # Pre-seed dictionaries with 0 so every label always appears cleanly
        # in the UI, even when a category or status currently has 0 tickets.
        status_counts: dict[str, int] = {status: 0 for status in VALID_STATUSES}
        priority_counts: dict[str, int] = {priority: 0 for priority in VALID_PRIORITIES}
        category_counts: dict[str, int] = {category: 0 for category in VALID_CATEGORIES}

        # Traverse the list of requests once (O(n) traversal).
        for req in all_requests:
            status_counts[req.status] = status_counts.get(req.status, 0) + 1
            priority_counts[req.priority] = priority_counts.get(req.priority, 0) + 1
            category_counts[req.category] = category_counts.get(req.category, 0) + 1

        high_plus_critical = (
            priority_counts.get("High", 0) + priority_counts.get("Critical", 0)
        )

        return DashboardSummary(
            total_requests=len(all_requests),
            open_requests=status_counts.get("Open", 0),
            in_progress_requests=status_counts.get("In Progress", 0),
            resolved_requests=status_counts.get("Resolved", 0),
            high_priority_requests=high_plus_critical,
            critical_requests=priority_counts.get("Critical", 0),
            status_counts=status_counts,
            priority_counts=priority_counts,
            category_counts=category_counts,
            recent_requests=all_requests[:recent_limit],
        )

