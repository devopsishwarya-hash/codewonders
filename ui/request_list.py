"""
================================================================================
MODULE: ui/request_list.py
PURPOSE:
    Renders the searchable, filterable Service Requests table with View Details,
    Edit, and Delete (with confirmation dialog) actions.

FLET CONCEPTS DEMONSTRATED:
    - DataTable inside horizontal ScrollMode for clean laptop/tablet display
    - Search TextField and Dropdown filters (`on_select`, `on_submit`)
    - AlertDialog for Details Preview and Delete Confirmation
    - Dynamic state updates (`table_container.content = ...; page.update()`)
================================================================================
"""

from typing import Callable
import flet as ft

from config.settings import VALID_CATEGORIES, VALID_PRIORITIES, VALID_STATUSES
from database.repository_interface import RequestRepositoryError
from models.service_request import ServiceRequest
from services.request_service import RequestService
from ui.components import (
    BORDER_SUBTLE,
    PRIMARY_VIOLET,
    TEXT_MUTED,
    TEXT_PRIMARY,
    build_priority_badge,
    build_section_card,
    build_status_badge,
    show_toast,
)


def build_request_list_view(
    page: ft.Page,
    request_service: RequestService,
    on_edit_request: Callable[[ServiceRequest], None],
    on_new_request: Callable[[], None],
) -> ft.Control:
    """
    PURPOSE:
        Build the All Service Requests management view with search, filters,
        sorting, view details modal, edit action, and delete confirmation dialog.
    """
    search_field = ft.TextField(
        hint_text="Search by ID (e.g., 3 or REQ-0003), Title, or Requester",
        prefix_icon=ft.Icons.SEARCH_ROUNDED,
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        focused_border_width=1.5,
        bgcolor="#FFFFFF",
        height=38,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        expand=True,
    )

    def labeled_filter(label_text: str, control: ft.Control) -> ft.Column:
        """Render a clean label above a filter dropdown."""
        return ft.Column(
            spacing=4,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Text(label_text, size=12, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                control,
            ],
        )

    category_filter = ft.Dropdown(
        value="All",
        options=[ft.DropdownOption(key="All", text="All Categories")]
        + [ft.DropdownOption(key=c, text=c) for c in VALID_CATEGORIES],
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        bgcolor="#FFFFFF",
        dense=True,
        menu_height=220,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        expand=True,
    )

    status_filter = ft.Dropdown(
        value="All",
        options=[ft.DropdownOption(key="All", text="All Statuses")]
        + [ft.DropdownOption(key=s, text=s) for s in VALID_STATUSES],
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        bgcolor="#FFFFFF",
        dense=True,
        menu_height=220,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        expand=True,
    )

    priority_filter = ft.Dropdown(
        value="All",
        options=[ft.DropdownOption(key="All", text="All Priorities")]
        + [ft.DropdownOption(key=p, text=p) for p in VALID_PRIORITIES],
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        bgcolor="#FFFFFF",
        dense=True,
        menu_height=220,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        expand=True,
    )

    sort_dropdown = ft.Dropdown(
        value="newest",
        options=[
            ft.DropdownOption(key="newest", text="Newest First"),
            ft.DropdownOption(key="oldest", text="Oldest First"),
            ft.DropdownOption(key="priority_high", text="Highest Priority"),
            ft.DropdownOption(key="id_asc", text="Request ID (Asc)"),
        ],
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        bgcolor="#FFFFFF",
        dense=True,
        menu_height=220,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        expand=True,
    )

    result_count_text = ft.Text("", size=12, color=TEXT_MUTED)
    table_holder = ft.Container()

    def open_details_dialog(req: ServiceRequest) -> None:
        """Open a clean read-only modal displaying the full request details."""
        dialog = ft.AlertDialog(
            modal=False,
            bgcolor="#FFFFFF",
            shape=ft.RoundedRectangleBorder(radius=16),
            title=ft.Row(
                spacing=10,
                controls=[
                    ft.Text(req.formatted_id, weight=ft.FontWeight.BOLD, color=PRIMARY_VIOLET),
                    build_status_badge(req.status),
                    build_priority_badge(req.priority),
                ],
            ),
            content=ft.Container(
                width=480,
                content=ft.Column(
                    tight=True,
                    spacing=10,
                    controls=[
                        ft.Text(req.title, size=16, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                        ft.Text(f"Category: {req.category}", size=13, color=TEXT_MUTED),
                        ft.Text(f"Requester: {req.requester_name}", size=13, color=TEXT_MUTED),
                        ft.Text(
                            f"Contact (Demo): {req.contact_information or 'Not provided'}",
                            size=13,
                            color=TEXT_MUTED,
                        ),
                        ft.Divider(height=1, color=BORDER_SUBTLE),
                        ft.Text("Description:", size=13, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                        ft.Container(
                            bgcolor="#F8FAFC",
                            border=ft.Border.all(1, BORDER_SUBTLE),
                            border_radius=8,
                            padding=12,
                            content=ft.Text(req.description, size=13, color=TEXT_PRIMARY),
                        ),
                        ft.Text(
                            f"Created: {req.created_at}  |  Updated: {req.updated_at}",
                            size=11,
                            color=TEXT_MUTED,
                        ),
                    ],
                ),
            ),
            actions=[
                ft.OutlinedButton(
                    content="Close",
                    on_click=lambda _: page.pop_dialog(),
                ),
                ft.FilledButton(
                    content="Edit Request",
                    icon=ft.Icons.EDIT_OUTLINED,
                    bgcolor=PRIMARY_VIOLET,
                    color="#FFFFFF",
                    on_click=lambda _: (page.pop_dialog(), on_edit_request(req)),
                ),
            ],
        )
        page.show_dialog(dialog)

    def confirm_delete_dialog(req: ServiceRequest) -> None:
        """
        PURPOSE:
            Show a confirmation dialog before deleting a ticket so users do not
            delete important records by mistake.
        """

        def perform_delete(_: ft.ControlEvent) -> None:
            page.pop_dialog()
            if req.id is None:
                return
            try:
                deleted = request_service.delete_request(req.id)
                if deleted:
                    show_toast(page, f"Deleted {req.formatted_id} successfully.")
                else:
                    show_toast(page, f"{req.formatted_id} was already removed.", is_error=True)
                refresh_table()
            except RequestRepositoryError as exc:
                show_toast(page, f"Delete failed: {exc}", is_error=True)

        dialog = ft.AlertDialog(
            modal=True,
            bgcolor="#FFFFFF",
            shape=ft.RoundedRectangleBorder(radius=16),
            title=ft.Row(
                spacing=8,
                controls=[
                    ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color="#DC2626"),
                    ft.Text("Confirm Deletion", weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                ],
            ),
            content=ft.Text(
                f"Are you sure you want to permanently delete {req.formatted_id} "
                f"('{req.title}')? This action cannot be undone.",
                size=14,
                color=TEXT_PRIMARY,
            ),
            actions=[
                ft.OutlinedButton(
                    content="Cancel",
                    on_click=lambda _: page.pop_dialog(),
                ),
                ft.FilledButton(
                    content="Delete Permanently",
                    icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                    bgcolor="#DC2626",
                    color="#FFFFFF",
                    on_click=perform_delete,
                ),
            ],
        )
        page.show_dialog(dialog)

    def refresh_table() -> None:
        """Query matching records from RequestService and rebuild DataTable."""
        try:
            requests = request_service.search_requests(
                search_text=search_field.value or "",
                category=category_filter.value or "All",
                status=status_filter.value or "All",
                priority=priority_filter.value or "All",
                sort_by=sort_dropdown.value or "newest",
            )
        except RequestRepositoryError as exc:
            result_count_text.value = "Database error"
            table_holder.content = ft.Container(
                padding=20,
                content=ft.Text(f"Could not load requests: {exc}", color="#DC2626"),
            )
            page.update()
            return

        result_count_text.value = f"Showing {len(requests)} matching request(s)"

        if not requests:
            table_holder.content = ft.Container(
                padding=28,
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                    controls=[
                        ft.Icon(ft.Icons.SEARCH_OFF_ROUNDED, size=40, color=TEXT_MUTED),
                        ft.Text(
                            "No service requests match your current search or filters.",
                            size=14,
                            weight=ft.FontWeight.W_600,
                            color=TEXT_PRIMARY,
                        ),
                        ft.FilledButton(
                            content="Create New Request",
                            icon=ft.Icons.ADD_ROUNDED,
                            bgcolor=PRIMARY_VIOLET,
                            color="#FFFFFF",
                            on_click=lambda _: on_new_request(),
                        ),
                    ],
                ),
            )
            page.update()
            return

        rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(
                        ft.Text(
                            req.formatted_id,
                            weight=ft.FontWeight.BOLD,
                            color=PRIMARY_VIOLET,
                        )
                    ),
                    ft.DataCell(
                        ft.Container(
                            width=220,
                            content=ft.Text(
                                req.title,
                                max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS,
                                weight=ft.FontWeight.W_500,
                            ),
                        )
                    ),
                    ft.DataCell(ft.Text(req.category, color=TEXT_MUTED)),
                    ft.DataCell(build_priority_badge(req.priority)),
                    ft.DataCell(build_status_badge(req.status)),
                    ft.DataCell(ft.Text(req.requester_name, color=TEXT_PRIMARY)),
                    ft.DataCell(ft.Text(req.short_created_date, color=TEXT_MUTED)),
                    ft.DataCell(
                        ft.Row(
                            spacing=2,
                            tight=True,
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.VISIBILITY_OUTLINED,
                                    icon_color="#0284C7",
                                    tooltip="View Details",
                                    on_click=lambda _, r=req: open_details_dialog(r),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.EDIT_OUTLINED,
                                    icon_color=PRIMARY_VIOLET,
                                    tooltip="Edit Request",
                                    on_click=lambda _, r=req: on_edit_request(r),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                                    icon_color="#DC2626",
                                    tooltip="Delete Request",
                                    on_click=lambda _, r=req: confirm_delete_dialog(r),
                                ),
                            ],
                        )
                    ),
                ]
            )
            for req in requests
        ]

        table_holder.content = ft.Row(
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.DataTable(
                    heading_row_color="#F8FAFC",
                    column_spacing=20,
                    data_row_min_height=52,
                    data_row_max_height=68,
                    columns=[
                        ft.DataColumn(label=ft.Text("ID", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Title", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Category", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Priority", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Status", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Requester", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Created", weight=ft.FontWeight.BOLD)),
                        ft.DataColumn(label=ft.Text("Actions", weight=ft.FontWeight.BOLD)),
                    ],
                    rows=rows,
                )
            ],
        )
        page.update()

    def reset_filters(_: ft.ControlEvent) -> None:
        search_field.value = ""
        category_filter.value = "All"
        status_filter.value = "All"
        priority_filter.value = "All"
        sort_dropdown.value = "newest"
        refresh_table()

    # Wire up search & filter events
    search_field.on_submit = lambda _: refresh_table()
    category_filter.on_select = lambda _: refresh_table()
    status_filter.on_select = lambda _: refresh_table()
    priority_filter.on_select = lambda _: refresh_table()
    sort_dropdown.on_select = lambda _: refresh_table()

    filter_bar = ft.Column(
        spacing=10,
        controls=[
            ft.Row(
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    search_field,
                    ft.FilledButton(
                        content="Search",
                        icon=ft.Icons.SEARCH_ROUNDED,
                        bgcolor=PRIMARY_VIOLET,
                        color="#FFFFFF",
                        on_click=lambda _: refresh_table(),
                    ),
                    ft.OutlinedButton(
                        content="Reset",
                        icon=ft.Icons.REFRESH_ROUNDED,
                        on_click=reset_filters,
                    ),
                ],
            ),
            ft.Row(
                spacing=10,
                controls=[
                    labeled_filter("Category", category_filter),
                    labeled_filter("Status", status_filter),
                    labeled_filter("Priority", priority_filter),
                    labeled_filter("Sort By", sort_dropdown),
                ],
            ),
            result_count_text,
        ],
    )

    # Perform initial load without calling page.update() before control is mounted
    initial_requests: list[ServiceRequest] = []
    initial_error: str = ""
    try:
        initial_requests = request_service.search_requests()
    except RequestRepositoryError as exc:
        initial_error = str(exc)

    if initial_error:
        result_count_text.value = "Database error"
        table_holder.content = ft.Container(
            padding=20,
            content=ft.Text(f"Could not load requests: {initial_error}", color="#DC2626"),
        )
    else:
        # Populate initial table synchronously before page.add()
        result_count_text.value = f"Showing {len(initial_requests)} matching request(s)"
        if not initial_requests:
            table_holder.content = ft.Container(
                padding=28,
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                    controls=[
                        ft.Icon(ft.Icons.INBOX_OUTLINED, size=40, color=TEXT_MUTED),
                        ft.Text(
                            "No service requests yet. Submit one to get started!",
                            size=14,
                            weight=ft.FontWeight.W_600,
                            color=TEXT_PRIMARY,
                        ),
                        ft.FilledButton(
                            content="Create New Request",
                            icon=ft.Icons.ADD_ROUNDED,
                            bgcolor=PRIMARY_VIOLET,
                            color="#FFFFFF",
                            on_click=lambda _: on_new_request(),
                        ),
                    ],
                ),
            )
        else:
            # Build initial rows directly via a local helper call without premature update
            rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(
                                req.formatted_id,
                                weight=ft.FontWeight.BOLD,
                                color=PRIMARY_VIOLET,
                            )
                        ),
                        ft.DataCell(
                            ft.Container(
                                width=220,
                                content=ft.Text(
                                    req.title,
                                    max_lines=2,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                    weight=ft.FontWeight.W_500,
                                ),
                            )
                        ),
                        ft.DataCell(ft.Text(req.category, color=TEXT_MUTED)),
                        ft.DataCell(build_priority_badge(req.priority)),
                        ft.DataCell(build_status_badge(req.status)),
                        ft.DataCell(ft.Text(req.requester_name, color=TEXT_PRIMARY)),
                        ft.DataCell(ft.Text(req.short_created_date, color=TEXT_MUTED)),
                        ft.DataCell(
                            ft.Row(
                                spacing=2,
                                tight=True,
                                controls=[
                                    ft.IconButton(
                                        icon=ft.Icons.VISIBILITY_OUTLINED,
                                        icon_color="#0284C7",
                                        tooltip="View Details",
                                        on_click=lambda _, r=req: open_details_dialog(r),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.EDIT_OUTLINED,
                                        icon_color=PRIMARY_VIOLET,
                                        tooltip="Edit Request",
                                        on_click=lambda _, r=req: on_edit_request(r),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                                        icon_color="#DC2626",
                                        tooltip="Delete Request",
                                        on_click=lambda _, r=req: confirm_delete_dialog(r),
                                    ),
                                ],
                            )
                        ),
                    ]
                )
                for req in initial_requests
            ]
            table_holder.content = ft.Row(
                scroll=ft.ScrollMode.AUTO,
                controls=[
                    ft.DataTable(
                        heading_row_color="#F8FAFC",
                        column_spacing=20,
                        data_row_min_height=52,
                        data_row_max_height=68,
                        columns=[
                            ft.DataColumn(label=ft.Text("ID", weight=ft.FontWeight.BOLD)),
                            ft.DataColumn(label=ft.Text("Title", weight=ft.FontWeight.BOLD)),
                            ft.DataColumn(label=ft.Text("Category", weight=ft.FontWeight.BOLD)),
                            ft.DataColumn(label=ft.Text("Priority", weight=ft.FontWeight.BOLD)),
                            ft.DataColumn(label=ft.Text("Status", weight=ft.FontWeight.BOLD)),
                            ft.DataColumn(label=ft.Text("Requester", weight=ft.FontWeight.BOLD)),
                            ft.DataColumn(label=ft.Text("Created", weight=ft.FontWeight.BOLD)),
                            ft.DataColumn(label=ft.Text("Actions", weight=ft.FontWeight.BOLD)),
                        ],
                        rows=rows,
                    )
                ],
            )

    list_card = ft.Container(
        bgcolor="#FFFFFF",
        border=ft.Border.all(1, BORDER_SUBTLE),
        border_radius=12,
        padding=ft.Padding.symmetric(horizontal=20, vertical=16),
        content=ft.Column(
            spacing=12,
            controls=[filter_bar, table_holder],
        ),
    )

    return ft.Column(
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[list_card],
    )

