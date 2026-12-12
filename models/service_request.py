"""
================================================================================
MODULE: models/service_request.py
PURPOSE:
    Defines the ServiceRequest data model (blueprint) representing a single
    campus helpdesk ticket in Python.

WHY THIS FILE EXISTS:
    Instead of passing loose, error-prone dictionaries everywhere, an OOP class
    gives every service request a clear structure, helpful helper properties
    (like formatted_id), and clean conversion methods between Python objects
    and database rows.

OOP CONCEPTS DEMONSTRATED:
    - Class and Instance Attributes (@dataclass)
    - Encapsulation (bundling data and related helper methods together)
    - Type Hints (making expected data types explicit for beginners)
    - Class Methods / Factory Methods (from_dict)
================================================================================
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional


def utc_now_iso() -> str:
    """
    PURPOSE:
        Generate the current timestamp as a clean UTC string.

    OUTPUT:
        String formatted like '2026-12-12 10:55:00' (UTC).
    """
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class ServiceRequest:
    """
    PURPOSE:
        Represents one campus service request ticket in the Helpdesk system.

    ATTRIBUTES:
        id: Unique numeric identifier assigned automatically by the database.
            None before the request has been saved to the database.
        title: Short summary of the problem (e.g., "Projector not turning on").
        description: Detailed explanation of the issue and location.
        category: Department/type (e.g., "IT Support", "Electrical").
        priority: Urgency level ("Low", "Medium", "High", "Critical").
        status: Current workflow stage ("Open", "In Progress", "Resolved", "Closed").
        requester_name: Name of the student, faculty, or staff reporting it.
        contact_information: Optional demo email/phone/extension.
        created_at: Timestamp when the request was first created.
        updated_at: Timestamp when the request was last updated.
    """

    title: str
    description: str
    category: str
    priority: str
    requester_name: str
    status: str = "Open"
    contact_information: str = ""
    id: Optional[int] = None
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    @property
    def formatted_id(self) -> str:
        """
        PURPOSE:
            Present the numeric database ID in a friendly helpdesk ticket code.

        EXAMPLE:
            id=1 -> "REQ-0001", id=42 -> "REQ-0042"
        """
        if self.id is None:
            return "NEW"
        return f"REQ-{self.id:04d}"

    @property
    def short_created_date(self) -> str:
        """Return just the YYYY-MM-DD date portion for compact table display."""
        if not self.created_at:
            return ""
        return str(self.created_at)[:10]

    def to_dict(self) -> dict[str, Any]:
        """
        PURPOSE:
            Convert this ServiceRequest object into a plain Python dictionary.

        WHERE IT IS USED:
            Useful for debugging, JSON serialization, tests, and passing data
            into DSA learning demonstrations.
        """
        return {
            "id": self.id,
            "formatted_id": self.formatted_id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "priority": self.priority,
            "status": self.status,
            "requester_name": self.requester_name,
            "contact_information": self.contact_information,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "ServiceRequest":
        """
        PURPOSE:
            Create a ServiceRequest object from a database dictionary row.

        INPUT:
            row: A dictionary returned by SQLite or TiDB/PyMySQL DictCursor.

        OUTPUT:
            A populated ServiceRequest instance.
        """
        created_val = row.get("created_at", "")
        updated_val = row.get("updated_at", "")

        # PyMySQL returns Python datetime objects for DATETIME columns,
        # whereas SQLite stores ISO strings. Normalize both to clean strings.
        if isinstance(created_val, datetime):
            created_str = created_val.strftime("%Y-%m-%d %H:%M:%S")
        else:
            created_str = str(created_val or "")

        if isinstance(updated_val, datetime):
            updated_str = updated_val.strftime("%Y-%m-%d %H:%M:%S")
        else:
            updated_str = str(updated_val or "")

        return cls(
            id=int(row["id"]) if row.get("id") is not None else None,
            title=str(row.get("title", "")),
            description=str(row.get("description", "")),
            category=str(row.get("category", "Other")),
            priority=str(row.get("priority", "Medium")),
            status=str(row.get("status", "Open")),
            requester_name=str(row.get("requester_name", "")),
            contact_information=str(row.get("contact_information") or ""),
            created_at=created_str,
            updated_at=updated_str,
        )

