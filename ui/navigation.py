"""
================================================================================
MODULE: ui/navigation.py
PURPOSE:
    Manages the main application shell: left navigation sidebar, top header bar
    with active database badge, and switching cleanly between screens.

FLET CONCEPTS DEMONSTRATED:
    - NavigationRail for clear multi-page navigation inside a single-page app
    - State management (tracking active tab index and optional editing_request)
    - Clean separation between shell layout and individual page views
================================================================================
"""

from typing import Optional
import flet as ft

from config.settings import settings
from models.service_request import ServiceRequest
from services.dashboard_service import DashboardService
from services.request_service import RequestService
from ui.about_view import build_about_view
from ui.components import (
    ACCENT_ORANGE,
    ACCENT_ORANGE_TINT,
    BG_CARD,
    BG_PAGE,
    BORDER_SUBTLE,
    PRIMARY_VIOLET,
    PRIMARY_VIOLET_TINT,
    TEXT_MUTED,
    TEXT_PRIMARY,
)
from ui.dashboard import build_dashboard_view
from ui.request_form import build_request_form_view
from ui.request_list import build_request_list_view


TAB_TITLES = {
    0: ("Helpdesk Dashboard", "Live overview of campus service requests"),
    1: ("All Service Requests", "Search, filter, update, and manage tickets"),
    2: ("New Service Request", "Submit a campus support or maintenance issue"),
    3: ("About & Credits", "Project credits, programme info, and system status"),
}


class HelpdeskAppShell:
    """
    PURPOSE:
        Coordinates navigation and state for a single browser user session.
    """

    def __init__(
        self,
        page: ft.Page,
        request_service: RequestService,
        dashboard_service: DashboardService,
        db_connected: bool,
        startup_error: str = "",
    ) -> None:
        self.page = page
        self.request_service = request_service
        self.dashboard_service = dashboard_service
        self.db_connected = db_connected
        self.startup_error = startup_error

        self.selected_tab: int = 0
        self.editing_request: Optional[ServiceRequest] = None

        self.header_title = ft.Text(
            TAB_TITLES[0][0],
            size=22,
            weight=ft.FontWeight.BOLD,
            color=TEXT_PRIMARY,
        )
        self.header_subtitle = ft.Text(
            TAB_TITLES[0][1],
            size=13,
            color=TEXT_MUTED,
        )
        self.content_area = ft.Container(expand=True, padding=20)

        self.nav_rail = ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=88,
            min_extended_width=200,
            bgcolor=BG_CARD,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.Icons.DASHBOARD_OUTLINED,
                    selected_icon=ft.Icons.DASHBOARD_ROUNDED,
                    label="Dashboard",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.LIST_ALT_OUTLINED,
                    selected_icon=ft.Icons.LIST_ALT_ROUNDED,
                    label="Requests",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.ADD_CIRCLE_OUTLINE_ROUNDED,
                    selected_icon=ft.Icons.ADD_CIRCLE_ROUNDED,
                    label="New Ticket",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.INFO_OUTLINE_ROUNDED,
                    selected_icon=ft.Icons.INFO_ROUNDED,
                    label="About",
                ),
            ],
            on_change=self._handle_nav_change,
        )

    def _handle_nav_change(self, e: ft.ControlEvent) -> None:
        """Switch active screen when a user clicks a NavigationRail item."""
        self.editing_request = None
        self.navigate_to(int(e.control.selected_index))

    def navigate_to(self, tab_index: int) -> None:
        """Switch to a specific tab index and re-render its view."""
        self.selected_tab = tab_index
        self.nav_rail.selected_index = tab_index
        if tab_index != 2:
            self.editing_request = None
        self.render_current_view()
        self.page.update()

    def open_edit_request(self, req: ServiceRequest) -> None:
        """Open the Request Form pre-filled with an existing ServiceRequest."""
        self.editing_request = req
        self.selected_tab = 2
        self.nav_rail.selected_index = 2
        self.render_current_view()
        self.page.update()

    def render_current_view(self) -> None:
        """Build the control tree for the currently selected tab."""
        if self.selected_tab == 2 and self.editing_request is not None:
            self.header_title.value = f"Edit {self.editing_request.formatted_id}"
            self.header_subtitle.value = "Update request details, priority, or status"
        else:
            title, subtitle = TAB_TITLES.get(self.selected_tab, ("Helpdesk", ""))
            self.header_title.value = title
            self.header_subtitle.value = subtitle

        if self.selected_tab == 0:
            self.content_area.content = build_dashboard_view(
                page=self.page,
                dashboard_service=self.dashboard_service,
                request_service=self.request_service,
                on_navigate_tab=self.navigate_to,
                on_edit_request=self.open_edit_request,
                on_refresh=lambda: self.navigate_to(0),
            )
        elif self.selected_tab == 1:
            self.content_area.content = build_request_list_view(
                page=self.page,
                request_service=self.request_service,
                on_edit_request=self.open_edit_request,
                on_new_request=lambda: self.navigate_to(2),
            )
        elif self.selected_tab == 2:
            self.content_area.content = build_request_form_view(
                page=self.page,
                request_service=self.request_service,
                editing_request=self.editing_request,
                on_saved=lambda: self.navigate_to(1),
                on_cancel=lambda: self.navigate_to(1 if self.editing_request else 0),
            )
        else:
            self.content_area.content = build_about_view(
                page=self.page,
                db_connected=self.db_connected,
            )

    def build(self) -> ft.Control:
        """Assemble and return the full root shell layout."""
        self.render_current_view()

        db_label = "TiDB Cloud" if settings.is_cloud_database() else "SQLite Local"
        db_badge = ft.Container(
            bgcolor=PRIMARY_VIOLET_TINT if self.db_connected else "#FEE2E2",
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
            border_radius=999,
            content=ft.Row(
                spacing=6,
                tight=True,
                controls=[
                    ft.Container(
                        width=8,
                        height=8,
                        border_radius=999,
                        bgcolor="#16A34A" if self.db_connected else "#DC2626",
                    ),
                    ft.Text(
                        f"DB: {db_label}",
                        size=12,
                        weight=ft.FontWeight.W_600,
                        color=PRIMARY_VIOLET if self.db_connected else "#B91C1C",
                    ),
                ],
            ),
        )

        brand_header = ft.Container(
            padding=ft.Padding.symmetric(horizontal=10, vertical=16),
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
                controls=[
                    ft.Container(
                        width=44,
                        height=44,
                        border_radius=12,
                        bgcolor=PRIMARY_VIOLET,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(
                            ft.Icons.SUPPORT_AGENT_ROUNDED,
                            color="#FFFFFF",
                            size=24,
                        ),
                    ),
                    ft.Text(
                        "CW",
                        size=13,
                        weight=ft.FontWeight.BOLD,
                        color=ACCENT_ORANGE,
                    ),
                ],
            ),
        )

        sidebar = ft.Container(
            bgcolor=BG_CARD,
            border=ft.Border.only(right=ft.BorderSide(1, BORDER_SUBTLE)),
            content=ft.Column(
                spacing=0,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    brand_header,
                    ft.Divider(height=1, color=BORDER_SUBTLE),
                    ft.Container(expand=True, content=self.nav_rail),
                ],
            ),
        )

        top_bar = ft.Container(
            bgcolor=BG_CARD,
            border=ft.Border.only(bottom=ft.BorderSide(1, BORDER_SUBTLE)),
            padding=ft.Padding.symmetric(horizontal=24, vertical=14),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                wrap=True,
                controls=[
                    ft.Column(
                        spacing=2,
                        controls=[self.header_title, self.header_subtitle],
                    ),
                    ft.Row(
                        spacing=10,
                        controls=[
                            db_badge,
                            ft.FilledButton(
                                content="New Request",
                                icon=ft.Icons.ADD_ROUNDED,
                                bgcolor=ACCENT_ORANGE,
                                color="#FFFFFF",
                                on_click=lambda _: self.navigate_to(2),
                            ),
                        ],
                    ),
                ],
            ),
        )

        main_column_controls: list[ft.Control] = [top_bar]
        if self.startup_error:
            main_column_controls.append(
                ft.Container(
                    bgcolor=ACCENT_ORANGE_TINT,
                    border=ft.Border.only(bottom=ft.BorderSide(1, "#FDBA74")),
                    padding=ft.Padding.symmetric(horizontal=24, vertical=10),
                    content=ft.Text(
                        f"Database initialization notice: {self.startup_error}",
                        size=13,
                        weight=ft.FontWeight.W_600,
                        color="#9A3412",
                    ),
                )
            )
        main_column_controls.append(self.content_area)

        main_area = ft.Container(
            expand=True,
            bgcolor=BG_PAGE,
            content=ft.Column(
                spacing=0,
                expand=True,
                controls=main_column_controls,
            ),
        )

        return ft.Row(
            spacing=0,
            expand=True,
            controls=[sidebar, main_area],
        )

