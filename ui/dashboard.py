"""
================================================================================
MODULE: ui/dashboard.py
PURPOSE:
    Renders the main Campus Helpdesk Dashboard showing live database metrics,
    summary breakdown bars (Status, Priority, Category), recent requests, and
    a live educational DSA Queue/Stack preview.

WHY THIS FILE EXISTS:
    Gives staff, students, and interviewers an instant overview of campus
    service workload—calculated directly from TiDB/SQLite records, never
    hardcoded.

FLET CONCEPTS DEMONSTRATED:
    - Responsive Row/Column layouts
    - Dynamic UI generation from Python dictionaries and lists
    - Event callbacks (navigating to create/edit/list screens)
================================================================================
"""

from typing import Callable
import flet as ft

from database.repository_interface import RequestRepositoryError
from models.service_request import ServiceRequest
from services.dashboard_service import DashboardService
from services.request_service import RequestService
from ui.components import (
    ACCENT_ORANGE,
    ACCENT_ORANGE_TINT,
    BORDER_SUBTLE,
    PRIMARY_VIOLET,
    PRIMARY_VIOLET_TINT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    build_priority_badge,
    build_section_card,
    build_stat_card,
    build_status_badge,
    build_summary_bar_row,
    show_toast,
)


STATUS_BAR_COLORS = {
    "Open": "#2563EB",
    "In Progress": "#F97316",
    "Resolved": "#16A34A",
    "Closed": "#64748B",
}

PRIORITY_BAR_COLORS = {
    "Low": "#64748B",
    "Medium": "#0284C7",
    "High": "#F97316",
    "Critical": "#DC2626",
}


def build_dashboard_view(
    page: ft.Page,
    dashboard_service: DashboardService,
    request_service: RequestService,
    on_navigate_tab: Callable[[int], None],
    on_edit_request: Callable[[ServiceRequest], None],
    on_refresh: Callable[[], None],
) -> ft.Control:
    """
    PURPOSE:
        Build and return the Dashboard page control tree.

    INPUT:
        page: Active Flet Page.
        dashboard_service: Service that calculates DB-backed summary metrics.
        request_service: Service used for sample loading & DSA queue/stack info.
        on_navigate_tab: Callback to switch sidebar tabs (e.g., to Requests or Form).
        on_edit_request: Callback to open a recent request in edit mode.
        on_refresh: Callback to reload the current Dashboard view.
    """
    try:
        summary = dashboard_service.get_summary(recent_limit=5)
        pending_queue = request_service.get_pending_dispatch_queue()
        recent_actions = request_service.get_recent_actions(limit=4)
    except RequestRepositoryError as exc:
        return build_section_card(
            title="Database Connection Error",
            subtitle="Unable to load live dashboard metrics.",
            body=ft.Column(
                spacing=12,
                controls=[
                    ft.Text(str(exc), color="#DC2626", size=14),
                    ft.FilledButton(
                        content="Retry Connection",
                        icon=ft.Icons.REFRESH_ROUNDED,
                        bgcolor=PRIMARY_VIOLET,
                        color="#FFFFFF",
                        on_click=lambda _: on_refresh(),
                    ),
                ],
            ),
        )

    # ------------------------------------------------------------------
    # 1. Top KPI Summary Cards (All values calculated from real DB rows)
    # ------------------------------------------------------------------
    kpi_row = ft.Row(
        wrap=True,
        spacing=14,
        run_spacing=14,
        controls=[
            build_stat_card(
                title="Total Requests",
                value=summary.total_requests,
                subtitle="All recorded tickets",
                icon=ft.Icons.ASSIGNMENT_ROUNDED,
                accent_color=PRIMARY_VIOLET,
                bg_tint=PRIMARY_VIOLET_TINT,
            ),
            build_stat_card(
                title="Open",
                value=summary.open_requests,
                subtitle="Waiting to be picked up",
                icon=ft.Icons.FIBER_NEW_ROUNDED,
                accent_color="#1D4ED8",
                bg_tint="#DBEAFE",
            ),
            build_stat_card(
                title="In Progress",
                value=summary.in_progress_requests,
                subtitle="Currently being handled",
                icon=ft.Icons.BUILD_CIRCLE_OUTLINED,
                accent_color=ACCENT_ORANGE,
                bg_tint=ACCENT_ORANGE_TINT,
            ),
            build_stat_card(
                title="Resolved",
                value=summary.resolved_requests,
                subtitle="Fixed and verified",
                icon=ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED,
                accent_color="#15803D",
                bg_tint="#DCFCE7",
            ),
            build_stat_card(
                title="High & Critical",
                value=summary.high_priority_requests,
                subtitle=f"{summary.critical_requests} Critical priority",
                icon=ft.Icons.PRIORITY_HIGH_ROUNDED,
                accent_color="#B91C1C",
                bg_tint="#FEE2E2",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 2. Summary Breakdown Cards (Status, Priority, Category)
    # ------------------------------------------------------------------
    status_card = ft.Container(
        expand=True,
        min_width=280,
        content=build_section_card(
            title="Requests by Status",
            subtitle="Calculated via Dictionary aggregation",
            body=ft.Column(
                spacing=12,
                controls=[
                    build_summary_bar_row(
                        label=status_name,
                        count=count,
                        total=summary.total_requests,
                        bar_color=STATUS_BAR_COLORS.get(status_name, PRIMARY_VIOLET),
                    )
                    for status_name, count in summary.status_counts.items()
                ],
            ),
        ),
    )

    priority_card = ft.Container(
        expand=True,
        min_width=280,
        content=build_section_card(
            title="Requests by Priority",
            subtitle="Urgency distribution across campus",
            body=ft.Column(
                spacing=12,
                controls=[
                    build_summary_bar_row(
                        label=prio_name,
                        count=count,
                        total=summary.total_requests,
                        bar_color=PRIORITY_BAR_COLORS.get(prio_name, PRIMARY_VIOLET),
                    )
                    for prio_name, count in summary.priority_counts.items()
                ],
            ),
        ),
    )

    category_card = ft.Container(
        expand=True,
        min_width=300,
        content=build_section_card(
            title="Requests by Category",
            subtitle="Workload across campus departments",
            body=ft.Column(
                spacing=10,
                controls=[
                    build_summary_bar_row(
                        label=cat_name,
                        count=count,
                        total=summary.total_requests,
                        bar_color=PRIMARY_VIOLET if idx % 2 == 0 else ACCENT_ORANGE,
                    )
                    for idx, (cat_name, count) in enumerate(
                        summary.category_counts.items()
                    )
                ],
            ),
        ),
    )

    breakdown_row = ft.Row(
        wrap=True,
        spacing=16,
        run_spacing=16,
        vertical_alignment=ft.CrossAxisAlignment.START,
        controls=[status_card, priority_card, category_card],
    )

    # ------------------------------------------------------------------
    # 3. Recent Requests Section + Optional One-Click Demo Seeder
    # ------------------------------------------------------------------
    def handle_load_samples(_: ft.ControlEvent) -> None:
        try:
            inserted = request_service.load_sample_demo_requests()
            show_toast(page, f"Loaded {inserted} demonstration campus tickets into database.")
            on_refresh()
        except RequestRepositoryError as exc:
            show_toast(page, f"Database error: {exc}", is_error=True)

    if summary.recent_requests:
        recent_rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(
                        ft.Text(
                            req.formatted_id,
                            weight=ft.FontWeight.BOLD,
                            color=PRIMARY_VIOLET,
                        )
                    ),
                    ft.DataCell(ft.Text(req.title, max_lines=1)),
                    ft.DataCell(ft.Text(req.category, color=TEXT_MUTED)),
                    ft.DataCell(build_priority_badge(req.priority)),
                    ft.DataCell(build_status_badge(req.status)),
                    ft.DataCell(ft.Text(req.short_created_date, color=TEXT_MUTED)),
                    ft.DataCell(
                        ft.IconButton(
                            icon=ft.Icons.EDIT_OUTLINED,
                            icon_color=PRIMARY_VIOLET,
                            tooltip="Edit Request",
                            on_click=lambda _, r=req: on_edit_request(r),
                        )
                    ),
                ]
            )
            for req in summary.recent_requests
        ]
        recent_body: ft.Control = ft.Row(
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.DataTable(
                    heading_row_color="#F8FAFC",
                    column_spacing=24,
                    columns=[
                        ft.DataColumn(label=ft.Text("ID", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Title", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Category", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Priority", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Status", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Date", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Edit", weight=ft.FontWeight.BOLD)),
                    ],
                    rows=recent_rows,
                )
            ],
        )
    else:
        recent_body = ft.Container(
            padding=20,
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
                controls=[
                    ft.Icon(ft.Icons.INBOX_OUTLINED, size=42, color=TEXT_MUTED),
                    ft.Text(
                        "No service requests found in the database yet.",
                        size=15,
                        weight=ft.FontWeight.W_600,
                        color=TEXT_PRIMARY,
                    ),
                    ft.Text(
                        "Create your first request or load 6 realistic campus demonstration tickets.",
                        size=13,
                        color=TEXT_MUTED,
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=12,
                        controls=[
                            ft.FilledButton(
                                content="Create First Request",
                                icon=ft.Icons.ADD_ROUNDED,
                                bgcolor=PRIMARY_VIOLET,
                                color="#FFFFFF",
                                on_click=lambda _: on_navigate_tab(2),
                            ),
                            ft.OutlinedButton(
                                content="Load Sample Demo Tickets",
                                icon=ft.Icons.AUTO_AWESOME_ROUNDED,
                                on_click=handle_load_samples,
                            ),
                        ],
                    ),
                ],
            ),
        )

    recent_card = build_section_card(
        title="Recent Service Requests",
        subtitle="Latest 5 requests fetched from the database",
        trailing=ft.TextButton(
            content="View All Requests →",
            on_click=lambda _: on_navigate_tab(1),
        ),
        body=recent_body,
    )

    # ------------------------------------------------------------------
    # 4. Educational DSA Live Corner (FIFO Queue + LIFO Stack preview)
    # ------------------------------------------------------------------
    next_ticket = pending_queue[0] if pending_queue else None
    queue_preview_text = (
        f"Next in FIFO Queue: {next_ticket.formatted_id} – {next_ticket.title} "
        f"({len(pending_queue)} active waiting)"
        if next_ticket
        else "FIFO Pending Queue is currently empty (0 Open/In Progress tickets)."
    )

    stack_controls = (
        [ft.Text(f"• {item}", size=12, color=TEXT_PRIMARY) for item in recent_actions]
        if recent_actions
        else [
            ft.Text(
                "No actions performed yet in this session (Stack is empty).",
                size=12,
                color=TEXT_MUTED,
            )
        ]
    )

    dsa_card = build_section_card(
        title="Educational DSA Live Corner",
        subtitle="Real-time demonstration of Queue (FIFO) and Stack (LIFO) inside the app",
        body=ft.Row(
            wrap=True,
            spacing=16,
            controls=[
                ft.Container(
                    expand=True,
                    min_width=280,
                    bgcolor="#F8FAFC",
                    border=ft.Border.all(1, BORDER_SUBTLE),
                    border_radius=10,
                    padding=14,
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Text(
                                "Pending Dispatch Queue (FIFO - collections.deque)",
                                size=13,
                                weight=ft.FontWeight.BOLD,
                                color=PRIMARY_VIOLET,
                            ),
                            ft.Text(queue_preview_text, size=12, color=TEXT_PRIMARY),
                        ],
                    ),
                ),
                ft.Container(
                    expand=True,
                    min_width=280,
                    bgcolor="#F8FAFC",
                    border=ft.Border.all(1, BORDER_SUBTLE),
                    border_radius=10,
                    padding=14,
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text(
                                "Recent Session Action History (LIFO Stack)",
                                size=13,
                                weight=ft.FontWeight.BOLD,
                                color=ACCENT_ORANGE,
                            ),
                            *stack_controls,
                        ],
                    ),
                ),
            ],
        ),
    )

    return ft.Column(
        spacing=20,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[kpi_row, breakdown_row, recent_card, dsa_card],
    )

