"""
================================================================================
MODULE: services/request_service.py
PURPOSE:
    Implements the Business Logic Layer (Layer 2) for creating, validating,
    searching, sorting, updating, and deleting campus service requests.

WHY THIS FILE EXISTS:
    In a clean Three-Layer Architecture:
      - Layer 1 (ui/) handles screens, buttons, and displaying messages.
      - Layer 2 (services/) enforces business rules and validation.
      - Layer 3 (database/) executes SQL queries.
    Putting validation and business rules here ensures that BOTH the Flet UI
    AND automated tests follow the exact same rules without duplicating code.

CONCEPTS DEMONSTRATED:
    - Input Validation & Custom Exceptions (ValidationError)
    - Dependency Injection (receiving a RequestRepository instead of hardcoding SQL)
    - Sorting using Python's O(n log n) Timsort + Dictionary rank lookup
    - Queue (FIFO) using collections.deque for pending request dispatch order
    - Stack (LIFO) using a Python list for in-memory recent action history
================================================================================
"""

from collections import deque
from typing import Optional

from config.settings import (
    PRIORITY_RANK,
    VALID_CATEGORIES,
    VALID_PRIORITIES,
    VALID_STATUSES,
)
from database.repository_interface import RequestRepository, RequestRepositoryError
from models.service_request import ServiceRequest, utc_now_iso


class ValidationError(ValueError):
    """
    PURPOSE:
        Raised when user-entered form data violates a business rule (e.g., an
        empty title or an unrecognized priority level).

    WHY IT EXISTS:
        Separating ValidationError from database errors allows the UI to tell
        the user clearly: "Please fix this input field" versus "Database
        connection failed."
    """


class RequestService:
    """
    PURPOSE:
        Coordinates all Helpdesk ticket workflows between the UI and database.

    INPUT TO __init__:
        repository: Any object implementing RequestRepository (SQLite or TiDB).
    """

    def __init__(self, repository: RequestRepository) -> None:
        """Store the database repository and initialize an educational action stack."""
        self.repository = repository

        # EDUCATIONAL STACK (LIFO - Last In, First Out):
        # Keeps a temporary in-memory history of recent actions performed
        # during the current run. Permanent records ALWAYS live in the database.
        self._action_history_stack: list[str] = []

    def _push_action_history(self, action_message: str) -> None:
        """
        DSA CONCEPT:
            Stack Push operation (list.append is O(1) amortized time).
        """
        self._action_history_stack.append(action_message)
        # Keep only the most recent 20 history notes in memory.
        if len(self._action_history_stack) > 20:
            self._action_history_stack.pop(0)

    def get_recent_actions(self, limit: int = 5) -> list[str]:
        """
        PURPOSE:
            Return the most recent in-memory actions in LIFO (newest-first) order.

        DSA CONCEPT:
            Reading from the top of a Stack without removing items (Peek/Slice).
        """
        if limit <= 0:
            return []
        return list(reversed(self._action_history_stack[-limit:]))

    @staticmethod
    def validate_request_fields(
        title: str,
        description: str,
        category: str,
        priority: str,
        status: str,
        requester_name: str,
        contact_information: str = "",
    ) -> dict[str, str]:
        """
        PURPOSE:
            Clean and validate every field of a service request before saving.

        INPUT:
            Raw string values from the UI form or test case.

        OUTPUT:
            A dictionary of trimmed, validated strings.

        RAISES:
            ValidationError with a clear message if any field is invalid.
        """
        cleaned_title = (title or "").strip()
        cleaned_description = (description or "").strip()
        cleaned_category = (category or "").strip()
        cleaned_priority = (priority or "").strip()
        cleaned_status = (status or "").strip()
        cleaned_requester = (requester_name or "").strip()
        cleaned_contact = (contact_information or "").strip()

        if not cleaned_title:
            raise ValidationError("Request title is required and cannot be empty.")
        if len(cleaned_title) < 3:
            raise ValidationError("Request title must be at least 3 characters long.")
        if len(cleaned_title) > 200:
            raise ValidationError("Request title cannot exceed 200 characters.")

        if not cleaned_description:
            raise ValidationError("Description is required so staff understand the issue.")
        if len(cleaned_description) < 5:
            raise ValidationError("Description must be at least 5 characters long.")
        if len(cleaned_description) > 2000:
            raise ValidationError("Description cannot exceed 2000 characters.")

        if cleaned_category not in VALID_CATEGORIES:
            raise ValidationError(
                f"Invalid category '{cleaned_category}'. "
                f"Allowed values: {', '.join(VALID_CATEGORIES)}."
            )

        if cleaned_priority not in VALID_PRIORITIES:
            raise ValidationError(
                f"Invalid priority '{cleaned_priority}'. "
                f"Allowed values: {', '.join(VALID_PRIORITIES)}."
            )

        if cleaned_status not in VALID_STATUSES:
            raise ValidationError(
                f"Invalid status '{cleaned_status}'. "
                f"Allowed values: {', '.join(VALID_STATUSES)}."
            )

        if not cleaned_requester:
            raise ValidationError("Requester name is required.")
        if len(cleaned_requester) < 2:
            raise ValidationError("Requester name must be at least 2 characters long.")
        if len(cleaned_requester) > 120:
            raise ValidationError("Requester name cannot exceed 120 characters.")

        if len(cleaned_contact) > 150:
            raise ValidationError("Contact information cannot exceed 150 characters.")

        return {
            "title": cleaned_title,
            "description": cleaned_description,
            "category": cleaned_category,
            "priority": cleaned_priority,
            "status": cleaned_status,
            "requester_name": cleaned_requester,
            "contact_information": cleaned_contact,
        }

    def create_request(
        self,
        title: str,
        description: str,
        category: str,
        priority: str,
        requester_name: str,
        contact_information: str = "",
        status: str = "Open",
    ) -> ServiceRequest:
        """
        PURPOSE:
            Validate inputs and save a brand-new service request to the database.
        """
        clean = self.validate_request_fields(
            title=title,
            description=description,
            category=category,
            priority=priority,
            status=status,
            requester_name=requester_name,
            contact_information=contact_information,
        )
        now_str = utc_now_iso()
        new_request = ServiceRequest(
            title=clean["title"],
            description=clean["description"],
            category=clean["category"],
            priority=clean["priority"],
            status=clean["status"],
            requester_name=clean["requester_name"],
            contact_information=clean["contact_information"],
            created_at=now_str,
            updated_at=now_str,
        )
        saved = self.repository.create_request(new_request)
        self._push_action_history(f"Created {saved.formatted_id}: {saved.title}")
        return saved

    def get_request(self, request_id: int) -> Optional[ServiceRequest]:
        """Retrieve a single ServiceRequest by ID, or None if not found."""
        if not isinstance(request_id, int) or request_id <= 0:
            raise ValidationError("Request ID must be a positive whole number.")
        return self.repository.get_request_by_id(request_id)

    def search_requests(
        self,
        search_text: str = "",
        category: str = "All",
        status: str = "All",
        priority: str = "All",
        sort_by: str = "newest",
    ) -> list[ServiceRequest]:
        """
        PURPOSE:
            Search and filter requests via parameterized SQL, then apply the
            user's chosen sort order.

        INPUT:
            search_text: Text matching ID (e.g. 'REQ-0001' or '1'), title, or requester.
            category: Category filter or 'All'.
            status: Status filter or 'All'.
            priority: Priority filter or 'All'.
            sort_by: One of 'newest', 'oldest', 'priority_high', 'id_asc'.

        OUTPUT:
            A list of matching ServiceRequest objects.

        DSA CONCEPT:
            Uses Python's built-in sorted() (Timsort algorithm, O(n log n) time)
            combined with O(1) dictionary lookups (PRIORITY_RANK) for priority
            ordering. Note that the initial filtering happens inside SQL so we
            do not load unnecessary rows into memory.
        """
        results = self.repository.list_requests(
            search_text=search_text,
            category=category,
            status=status,
            priority=priority,
        )
        return self.sort_requests(results, sort_by=sort_by)

    @staticmethod
    def sort_requests(
        requests: list[ServiceRequest],
        sort_by: str = "newest",
    ) -> list[ServiceRequest]:
        """
        PURPOSE:
            Sort an in-memory list of ServiceRequest objects cleanly.

        TIME COMPLEXITY:
            O(n log n) using Python's built-in Timsort algorithm.
        """
        if sort_by == "oldest":
            return sorted(requests, key=lambda r: (r.created_at, r.id or 0))
        if sort_by == "priority_high":
            return sorted(
                requests,
                key=lambda r: (PRIORITY_RANK.get(r.priority, 0), r.id or 0),
                reverse=True,
            )
        if sort_by == "id_asc":
            return sorted(requests, key=lambda r: (r.id or 0))
        # Default: "newest"
        return sorted(requests, key=lambda r: (r.created_at, r.id or 0), reverse=True)

    def update_request(
        self,
        request_id: int,
        title: str,
        description: str,
        category: str,
        priority: str,
        status: str,
        requester_name: str,
        contact_information: str = "",
    ) -> ServiceRequest:
        """
        PURPOSE:
            Validate updated fields and persist changes to an existing ticket.

        RAISES:
            ValidationError if fields are invalid or the request ID does not exist.
        """
        if not isinstance(request_id, int) or request_id <= 0:
            raise ValidationError("Request ID must be a positive whole number.")

        existing = self.repository.get_request_by_id(request_id)
        if existing is None:
            raise ValidationError(f"Service request #{request_id} was not found.")

        clean = self.validate_request_fields(
            title=title,
            description=description,
            category=category,
            priority=priority,
            status=status,
            requester_name=requester_name,
            contact_information=contact_information,
        )

        existing.title = clean["title"]
        existing.description = clean["description"]
        existing.category = clean["category"]
        existing.priority = clean["priority"]
        existing.status = clean["status"]
        existing.requester_name = clean["requester_name"]
        existing.contact_information = clean["contact_information"]
        existing.updated_at = utc_now_iso()

        updated = self.repository.update_request(existing)
        if updated is None:
            raise RequestRepositoryError(f"Failed to update request #{request_id}.")

        self._push_action_history(
            f"Updated {updated.formatted_id} -> {updated.status} ({updated.priority})"
        )
        return updated

    def delete_request(self, request_id: int) -> bool:
        """
        PURPOSE:
            Delete a service request after verifying the ID is valid.

        OUTPUT:
            True if deleted, False if the ID did not exist.
        """
        if not isinstance(request_id, int) or request_id <= 0:
            raise ValidationError("Request ID must be a positive whole number.")

        deleted = self.repository.delete_request(request_id)
        if deleted:
            self._push_action_history(f"Deleted REQ-{request_id:04d}")
        return deleted

    def get_pending_dispatch_queue(self) -> deque[ServiceRequest]:
        """
        PURPOSE:
            Build a FIFO (First-In, First-Out) processing queue of all active
            ('Open' and 'In Progress') tickets ordered from oldest to newest.

        DSA CONCEPT:
            Queue using collections.deque. Oldest pending tickets appear at the
            front of the queue so support technicians handle them fairly in order.
        """
        all_requests = self.repository.list_requests()
        oldest_first = self.sort_requests(all_requests, sort_by="oldest")
        pending_queue: deque[ServiceRequest] = deque()
        for req in oldest_first:
            if req.status in {"Open", "In Progress"}:
                pending_queue.append(req)
        return pending_queue

    def load_sample_demo_requests(self) -> int:
        """
        PURPOSE:
            Insert 6 realistic demonstration campus tickets into the database
            (only intended when a trainer/student clicks 'Load Sample Data' for
            an empty database demonstration).

        OUTPUT:
            Number of sample requests inserted.
        """
        samples = [
            {
                "title": "Classroom 204 Projector No Signal",
                "description": "HDMI cable connected to podium laptop shows 'No Signal' on Epson projector.",
                "category": "Classroom Equipment",
                "priority": "High",
                "status": "Open",
                "requester_name": "Prof. Ananya Sharma",
                "contact_information": "demo-ext-204@campus.edu",
            },
            {
                "title": "Computer Lab 2 PC-14 Not Booting",
                "description": "System powers on with two short beeps and blank monitor before Python lab.",
                "category": "Computer/Laboratory",
                "priority": "Critical",
                "status": "In Progress",
                "requester_name": "Rohan Verma (Lab Assistant)",
                "contact_information": "demo-lab2@campus.edu",
            },
            {
                "title": "Library Second Floor Wi-Fi Intermittent",
                "description": "Students disconnecting every 10 minutes near the east reading tables.",
                "category": "IT Support",
                "priority": "High",
                "status": "Open",
                "requester_name": "Meera Nair",
                "contact_information": "demo-library@campus.edu",
            },
            {
                "title": "Block B Corridor Tube Light Flickering",
                "description": "LED fixture outside Room B-105 flickers continuously.",
                "category": "Electrical",
                "priority": "Medium",
                "status": "Resolved",
                "requester_name": "Suresh Kulkarni",
                "contact_information": "demo-blockb@campus.edu",
            },
            {
                "title": "Seminar Hall AC Water Leakage",
                "description": "Minor condensation drip near the back wall AC unit.",
                "category": "Maintenance",
                "priority": "Medium",
                "status": "Open",
                "requester_name": "Kavita Joshi",
                "contact_information": "demo-admin@campus.edu",
            },
            {
                "title": "Auditorium Deep Cleaning Before Placement Drive",
                "description": "Requesting stage and seating sanitization before Monday campus interviews.",
                "category": "Housekeeping",
                "priority": "Low",
                "status": "Closed",
                "requester_name": "Placement Cell Demo",
                "contact_information": "demo-placement@campus.edu",
            },
        ]
        created_count = 0
        for item in samples:
            self.create_request(**item)
            created_count += 1
        return created_count

