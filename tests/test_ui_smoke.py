"""
================================================================================
TEST SUITE: tests/test_ui_smoke.py
PURPOSE:
    Smoke-tests the Flet UI builders (Dashboard, Request List, Request Form,
    About View, Navigation Shell, and Developer Avatar fallback) without
    requiring a live Chrome DevTools browser session.
================================================================================
"""

from pathlib import Path
import flet as ft

from database.sqlite_repository import SQLiteRepository
from services.dashboard_service import DashboardService
from services.request_service import RequestService
from ui.about_view import build_about_view
from ui.dashboard import build_dashboard_view
from ui.navigation import HelpdeskAppShell
from ui.request_form import build_request_form_view
from ui.request_list import build_request_list_view
from ui.welcome_dialog import build_developer_avatar


class DummyStore:
    def __init__(self) -> None:
        self._data = {}

    def get(self, key: str):
        return self._data.get(key)

    def set(self, key: str, value) -> None:
        self._data[key] = value


class DummySession:
    def __init__(self) -> None:
        self.store = DummyStore()


class DummyPage:
    """Minimal Page stub so UI view builders can be tested in Python."""

    def __init__(self) -> None:
        self.session = DummySession()
        self.dialogs: list = []

    def update(self) -> None:
        pass

    def show_dialog(self, dialog) -> None:
        self.dialogs.append(dialog)

    def pop_dialog(self):
        if self.dialogs:
            return self.dialogs.pop()
        return None


def test_ui_views_build_without_errors(tmp_path: Path) -> None:
    repo = SQLiteRepository(tmp_path / "ui_smoke.db")
    repo.initialize_schema()
    req_service = RequestService(repo)
    dash_service = DashboardService(repo)

    # Seed one sample ticket so tables, badges, and bars exercise data rendering
    created = req_service.create_request(
        title="Smoke Test Projector Issue",
        description="Checking UI rendering for projector ticket.",
        category="Classroom Equipment",
        priority="High",
        requester_name="QA Runner",
    )

    page = DummyPage()

    dash = build_dashboard_view(
        page=page,  # type: ignore[arg-type]
        dashboard_service=dash_service,
        request_service=req_service,
        on_navigate_tab=lambda _: None,
        on_edit_request=lambda _: None,
        on_refresh=lambda: None,
    )
    assert isinstance(dash, ft.Control)

    req_list = build_request_list_view(
        page=page,  # type: ignore[arg-type]
        request_service=req_service,
        on_edit_request=lambda _: None,
        on_new_request=lambda: None,
    )
    assert isinstance(req_list, ft.Control)

    create_form = build_request_form_view(
        page=page,  # type: ignore[arg-type]
        request_service=req_service,
        on_saved=lambda: None,
        on_cancel=lambda: None,
    )
    assert isinstance(create_form, ft.Control)

    edit_form = build_request_form_view(
        page=page,  # type: ignore[arg-type]
        request_service=req_service,
        on_saved=lambda: None,
        on_cancel=lambda: None,
        editing_request=created,
    )
    assert isinstance(edit_form, ft.Control)

    about = build_about_view(page=page, db_connected=True)  # type: ignore[arg-type]
    assert isinstance(about, ft.Control)

    shell = HelpdeskAppShell(
        page=page,  # type: ignore[arg-type]
        request_service=req_service,
        dashboard_service=dash_service,
        db_connected=True,
    )
    root = shell.build()
    assert isinstance(root, ft.Control)

    avatar = build_developer_avatar()
    assert isinstance(avatar, ft.Control)

