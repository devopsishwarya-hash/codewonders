"""
================================================================================
TEST SUITE: tests/test_helpdesk.py
PURPOSE:
    Automated unit and integration tests covering:
      - Input validation (empty title, invalid priority/status/category)
      - Full CRUD lifecycle (Create, Read, Update, Delete)
      - Search (by ID, REQ-xxxx code, title, requester) & multi-filter queries
      - Dashboard live DB aggregation accuracy
      - Persistence across application restarts (new SQLiteRepository instance)
      - Database failure & invalid credentials security (no password leakage)

HOW TO RUN:
    pytest -v
================================================================================
"""

from pathlib import Path
import pytest

from config.settings import AppSettings
from database.connection import get_repository
from database.repository_interface import RequestRepositoryError
from database.sqlite_repository import SQLiteRepository
from database.tidb_repository import TiDBRepository
from services.dashboard_service import DashboardService
from services.request_service import RequestService, ValidationError


@pytest.fixture()
def temp_db_path(tmp_path: Path) -> Path:
    """Provide an isolated temporary SQLite database path per test."""
    return tmp_path / "test_campus_helpdesk.db"


@pytest.fixture()
def services(temp_db_path: Path) -> tuple[RequestService, DashboardService]:
    """Initialize SQLiteRepository, schema, RequestService, and DashboardService."""
    repo = SQLiteRepository(temp_db_path)
    repo.initialize_schema()
    return RequestService(repo), DashboardService(repo)


def test_empty_title_rejected(services: tuple[RequestService, DashboardService]) -> None:
    req_service, _ = services
    with pytest.raises(ValidationError, match="title"):
        req_service.create_request(
            title="   ",
            description="Projector bulb needs replacement in Room 101.",
            category="Classroom Equipment",
            priority="High",
            requester_name="Prof. Rao",
        )


def test_invalid_priority_rejected(services: tuple[RequestService, DashboardService]) -> None:
    req_service, _ = services
    with pytest.raises(ValidationError, match="priority"):
        req_service.create_request(
            title="Lab AC Broken",
            description="Air conditioner in Lab 1 is not cooling.",
            category="Maintenance",
            priority="SuperUrgent",
            requester_name="Asha",
        )


def test_invalid_status_rejected(services: tuple[RequestService, DashboardService]) -> None:
    req_service, _ = services
    with pytest.raises(ValidationError, match="status"):
        req_service.create_request(
            title="Wi-Fi Down",
            description="No Wi-Fi signal on second floor.",
            category="IT Support",
            priority="High",
            status="Archived",
            requester_name="Vikram",
        )


def test_invalid_category_rejected(services: tuple[RequestService, DashboardService]) -> None:
    req_service, _ = services
    with pytest.raises(ValidationError, match="category"):
        req_service.create_request(
            title="Cafeteria Table",
            description="Table leg is loose.",
            category="Cafeteria",
            priority="Low",
            requester_name="Meera",
        )


def test_create_search_update_delete_lifecycle(
    services: tuple[RequestService, DashboardService],
) -> None:
    req_service, dash_service = services

    # 1. Create
    created = req_service.create_request(
        title="Computer Lab 3 Monitor Flickering",
        description="PC-08 display flickers during Python practicals.",
        category="Computer/Laboratory",
        priority="High",
        requester_name="Rohan Verma",
        contact_information="demo-lab3@campus.edu",
    )
    assert created.id is not None
    assert created.formatted_id == f"REQ-{created.id:04d}"
    assert created.status == "Open"

    # 2. Search existing by REQ code, numeric ID, and title
    by_code = req_service.search_requests(search_text=created.formatted_id)
    assert len(by_code) == 1 and by_code[0].id == created.id

    by_num = req_service.search_requests(search_text=str(created.id))
    assert len(by_num) == 1

    by_title = req_service.search_requests(search_text="Flickering")
    assert len(by_title) == 1

    # 3. Search non-existing record
    missing = req_service.search_requests(search_text="NonExistentTicketXYZ")
    assert missing == []

    # 4. Update request (title, priority, status)
    updated = req_service.update_request(
        request_id=created.id,
        title="Computer Lab 3 Monitor Replaced",
        description="Replaced faulty VGA cable and verified display.",
        category="Computer/Laboratory",
        priority="Medium",
        status="Resolved",
        requester_name="Rohan Verma",
        contact_information="demo-lab3@campus.edu",
    )
    assert updated.title == "Computer Lab 3 Monitor Replaced"
    assert updated.priority == "Medium"
    assert updated.status == "Resolved"

    # 5. Dashboard reflects live DB state
    summary = dash_service.get_summary()
    assert summary.total_requests == 1
    assert summary.resolved_requests == 1
    assert summary.open_requests == 0

    # 6. Delete request
    assert req_service.delete_request(created.id) is True
    assert req_service.get_request(created.id) is None
    assert req_service.delete_request(created.id) is False


def test_invalid_or_missing_id_handling(
    services: tuple[RequestService, DashboardService],
) -> None:
    req_service, _ = services
    with pytest.raises(ValidationError):
        req_service.get_request(0)

    with pytest.raises(ValidationError):
        req_service.update_request(
            request_id=99999,
            title="Missing Ticket",
            description="Does not exist in database.",
            category="Other",
            priority="Low",
            status="Open",
            requester_name="Tester",
        )


def test_filtering_sorting_and_persistence_across_restart(temp_db_path: Path) -> None:
    # Session 1: Create multiple records
    repo1 = SQLiteRepository(temp_db_path)
    repo1.initialize_schema()
    service1 = RequestService(repo1)

    r1 = service1.create_request(
        title="Router Offline",
        description="Main router needs reboot.",
        category="IT Support",
        priority="Critical",
        status="Open",
        requester_name="Alice",
    )
    r2 = service1.create_request(
        title="Bench Screw Loose",
        description="Bench in room 102 needs tightening.",
        category="Maintenance",
        priority="Low",
        status="In Progress",
        requester_name="Bob",
    )

    # Filter by category & priority
    filtered = service1.search_requests(category="IT Support", priority="Critical")
    assert [r.id for r in filtered] == [r1.id]

    # Sort by priority_high
    sorted_high = service1.search_requests(sort_by="priority_high")
    assert sorted_high[0].id == r1.id and sorted_high[1].id == r2.id

    # Session 2: Simulate full application restart with a fresh repository
    repo2 = SQLiteRepository(temp_db_path)
    repo2.initialize_schema()
    service2 = RequestService(repo2)
    dash2 = DashboardService(repo2)

    persisted = service2.search_requests()
    assert len(persisted) == 2
    summary = dash2.get_summary()
    assert summary.total_requests == 2
    assert summary.open_requests == 1
    assert summary.in_progress_requests == 1
    assert summary.critical_requests == 1
    assert summary.high_priority_requests == 1


def test_tidb_missing_credentials_raises_clean_error_without_secret_leak() -> None:
    bad_settings = AppSettings(
        app_name="Test",
        app_env="test",
        host="127.0.0.1",
        port=8000,
        db_backend="tidb",
        sqlite_db_path=Path("unused.db"),
        tidb_host="",
        tidb_port=4000,
        tidb_user="",
        tidb_password="SuperSecretPassword123!",
        tidb_database="",
        tidb_ssl_ca="",
        tidb_ssl_verify_cert=True,
    )
    with pytest.raises(RequestRepositoryError) as exc_info:
        get_repository(bad_settings)
    assert "SuperSecretPassword123!" not in str(exc_info.value)
    assert bad_settings.get_safe_summary()["tidb_password"] == "********"


def test_tidb_invalid_host_connection_failure_handled_gracefully() -> None:
    unreachable_settings = AppSettings(
        app_name="Test",
        app_env="test",
        host="127.0.0.1",
        port=8000,
        db_backend="tidb",
        sqlite_db_path=Path("unused.db"),
        tidb_host="invalid.tidb.host.local",
        tidb_port=4000,
        tidb_user="demo_user",
        tidb_password="SecretDemoPassword999",
        tidb_database="campus_helpdesk",
        tidb_ssl_ca="",
        tidb_ssl_verify_cert=True,
    )
    repo = TiDBRepository(unreachable_settings)
    assert repo.health_check() is False
    with pytest.raises(RequestRepositoryError) as exc_info:
        repo.count_all()
    assert "SecretDemoPassword999" not in str(exc_info.value)

