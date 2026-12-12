"""
================================================================================
MODULE: app.py
PURPOSE:
    Main entry point for the CodeWonders Campus Service Request & Helpdesk
    Management System.

HOW THIS FILE RUNS IN BOTH ENVIRONMENTS:
    1. Local Development (Windows Laptop):
           python app.py
       Starts the Flet web server locally and opens the app in your browser.
    2. Cloud Production (Render):
           uvicorn app:app --host 0.0.0.0 --port $PORT
       Uvicorn loads the exported ASGI FastAPI application object named `app`.

ARCHITECTURE SUMMARY:
    Browser -> Flet Server-Side Python App (ui/) -> Services (services/)
            -> Repository (database/) -> SQLite (Local) OR TiDB Cloud (Prod)
================================================================================
"""

from pathlib import Path
import flet as ft

from config.settings import BASE_DIR, settings
from database.connection import get_repository
from database.repository_interface import RequestRepositoryError
from services.dashboard_service import DashboardService
from services.request_service import RequestService
from ui.components import BG_PAGE, PRIMARY_VIOLET
from ui.navigation import HelpdeskAppShell
from ui.welcome_dialog import show_welcome_dialog_if_first_visit


def initialize_services() -> tuple[RequestService, DashboardService, bool, str]:
    """
    PURPOSE:
        Initialize the database repository, ensure tables exist, and wire up
        Layer 2 Business Logic services.

    OUTPUT:
        (request_service, dashboard_service, db_connected, startup_error_message)
    """
    try:
        repository = get_repository(settings)
        repository.initialize_schema()
        db_ok = repository.health_check()
        return (
            RequestService(repository),
            DashboardService(repository),
            db_ok,
            "" if db_ok else "Database health check returned False.",
        )
    except RequestRepositoryError as exc:
        # Keep the UI alive even if TiDB credentials are not yet configured or
        # unreachable so the user sees a clear diagnostic message instead of a
        # silent crash, without faking persistence in a fallback file.
        from database.repository_interface import RequestRepository
        from models.service_request import ServiceRequest

        err_msg = str(exc)

        class DisconnectedRepository(RequestRepository):
            def initialize_schema(self) -> None:
                raise RequestRepositoryError(err_msg)

            def health_check(self) -> bool:
                return False

            def create_request(self, request: ServiceRequest) -> ServiceRequest:
                raise RequestRepositoryError(err_msg)

            def get_request_by_id(self, request_id: int):
                raise RequestRepositoryError(err_msg)

            def list_requests(self, *args, **kwargs):
                raise RequestRepositoryError(err_msg)

            def update_request(self, request: ServiceRequest):
                raise RequestRepositoryError(err_msg)

            def delete_request(self, request_id: int) -> bool:
                raise RequestRepositoryError(err_msg)

            def count_all(self) -> int:
                raise RequestRepositoryError(err_msg)

        disconnected_repo = DisconnectedRepository()
        return (
            RequestService(disconnected_repo),
            DashboardService(disconnected_repo),
            False,
            err_msg,
        )


def main(page: ft.Page) -> None:
    """
    PURPOSE:
        Flet entry function invoked once for every new browser session.

    FLET CONCEPTS DEMONSTRATED:
        - Page configuration (title, theme, padding, background color)
        - Mounting the root layout control via page.add()
        - Showing a one-time welcome popup per browser session
    """
    page.title = settings.app_name
    page.bgcolor = BG_PAGE
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=PRIMARY_VIOLET)

    request_service, dashboard_service, db_connected, startup_error = initialize_services()

    shell = HelpdeskAppShell(
        page=page,
        request_service=request_service,
        dashboard_service=dashboard_service,
        db_connected=db_connected,
        startup_error=startup_error,
    )
    page.add(shell.build())
    page.update()

    # Show the CodeWonders Developer Credit popup once per browser session.
    show_welcome_dialog_if_first_visit(page)


# Export ASGI application for Render / Uvicorn production deployment:
#   uvicorn app:app --host 0.0.0.0 --port $PORT
ASSETS_DIR = str(BASE_DIR / "assets")
app = ft.run(main, export_asgi_app=True, assets_dir=ASSETS_DIR)


if __name__ == "__main__":
    # Local development runner: opens the application in the default browser.
    ft.run(
        main,
        host=settings.host,
        port=settings.port,
        view=ft.AppView.WEB_BROWSER,
        assets_dir=ASSETS_DIR,
    )
