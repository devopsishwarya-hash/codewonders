"""
================================================================================
MODULE: ui/request_form.py
PURPOSE:
    Renders the Create / Update Service Request form in Flet.

WHY THIS FILE EXISTS:
    Using ONE reusable form component for both Creating a new request and Editing
    an existing request avoids duplicating layout and validation handling.

FLET CONCEPTS DEMONSTRATED:
    - Form Controls (TextField, Dropdown, FilledButton, OutlinedButton)
    - Controlled State & Pre-filling values in Edit Mode
    - Error handling (catching ValidationError & RequestRepositoryError and
      displaying clear inline feedback)
================================================================================
"""

from typing import Callable, Optional
import flet as ft

from config.settings import VALID_CATEGORIES, VALID_PRIORITIES, VALID_STATUSES
from database.repository_interface import RequestRepositoryError
from models.service_request import ServiceRequest
from services.request_service import RequestService, ValidationError
from ui.components import (
    ACCENT_ORANGE_TINT,
    BORDER_SUBTLE,
    PRIMARY_VIOLET,
    PRIMARY_VIOLET_TINT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    build_section_card,
    show_toast,
)


def build_request_form_view(
    page: ft.Page,
    request_service: RequestService,
    on_saved: Callable[[], None],
    on_cancel: Callable[[], None],
    editing_request: Optional[ServiceRequest] = None,
) -> ft.Control:
    """
    PURPOSE:
        Build either a blank 'New Service Request' form or a pre-filled
        'Edit Service Request' form.

    INPUT:
        page: Active Flet Page.
        request_service: Business Logic service handling validation & saving.
        on_saved: Callback executed after successful create or update.
        on_cancel: Callback executed when the user clicks Cancel.
        editing_request: Existing ServiceRequest if editing, else None.
    """
    is_edit_mode = editing_request is not None and editing_request.id is not None

    error_banner_text = ft.Text("", color="#B91C1C", size=13, weight=ft.FontWeight.W_600)
    error_banner = ft.Container(
        visible=False,
        bgcolor="#FEE2E2",
        border=ft.Border.all(1, "#FCA5A5"),
        border_radius=10,
        padding=12,
        content=ft.Row(
            spacing=10,
            controls=[
                ft.Icon(ft.Icons.ERROR_OUTLINE_ROUNDED, color="#B91C1C", size=20),
                ft.Container(content=error_banner_text, expand=True),
            ],
        ),
    )

    title_field = ft.TextField(
        label="Request Title *",
        hint_text="e.g., Projector in Classroom 204 shows No Signal",
        value=editing_request.title if is_edit_mode else "",
        border_radius=10,
        expand=True,
    )

    category_dropdown = ft.Dropdown(
        label="Category *",
        value=editing_request.category if is_edit_mode else VALID_CATEGORIES[0],
        options=[ft.DropdownOption(key=c, text=c) for c in VALID_CATEGORIES],
        border_radius=10,
        expand=True,
    )

    priority_dropdown = ft.Dropdown(
        label="Priority *",
        value=editing_request.priority if is_edit_mode else "Medium",
        options=[ft.DropdownOption(key=p, text=p) for p in VALID_PRIORITIES],
        border_radius=10,
        expand=True,
    )

    status_dropdown = ft.Dropdown(
        label="Status *",
        value=editing_request.status if is_edit_mode else "Open",
        options=[ft.DropdownOption(key=s, text=s) for s in VALID_STATUSES],
        border_radius=10,
        expand=True,
    )

    requester_field = ft.TextField(
        label="Requester Name *",
        hint_text="e.g., Prof. Ananya Sharma or Student Team",
        value=editing_request.requester_name if is_edit_mode else "",
        border_radius=10,
        expand=True,
    )

    contact_field = ft.TextField(
        label="Contact Information (Optional - Demo Only)",
        hint_text="e.g., demo-lab2@campus.edu or Ext. 204",
        value=editing_request.contact_information if is_edit_mode else "",
        border_radius=10,
        expand=True,
    )

    description_field = ft.TextField(
        label="Detailed Description *",
        hint_text="Describe the problem, building/room number, and any error details...",
        value=editing_request.description if is_edit_mode else "",
        multiline=True,
        min_lines=4,
        max_lines=7,
        border_radius=10,
    )

    def handle_submit(_: ft.ControlEvent) -> None:
        """Validate form fields via RequestService and save to database."""
        error_banner.visible = False
        try:
            if is_edit_mode and editing_request is not None and editing_request.id is not None:
                updated = request_service.update_request(
                    request_id=editing_request.id,
                    title=title_field.value or "",
                    description=description_field.value or "",
                    category=category_dropdown.value or "",
                    priority=priority_dropdown.value or "",
                    status=status_dropdown.value or "",
                    requester_name=requester_field.value or "",
                    contact_information=contact_field.value or "",
                )
                show_toast(page, f"Updated {updated.formatted_id} successfully.")
            else:
                created = request_service.create_request(
                    title=title_field.value or "",
                    description=description_field.value or "",
                    category=category_dropdown.value or "",
                    priority=priority_dropdown.value or "",
                    status=status_dropdown.value or "Open",
                    requester_name=requester_field.value or "",
                    contact_information=contact_field.value or "",
                )
                show_toast(
                    page,
                    f"Created {created.formatted_id} ('{created.title}') successfully.",
                )
            on_saved()
        except ValidationError as exc:
            error_banner_text.value = str(exc)
            error_banner.visible = True
            page.update()
        except RequestRepositoryError as exc:
            error_banner_text.value = f"Database error: {exc}"
            error_banner.visible = True
            show_toast(page, "Could not save request due to a database error.", is_error=True)
            page.update()

    # Read-only metadata banner showing automatic Request ID & timestamp
    meta_chips = ft.Row(
        wrap=True,
        spacing=12,
        controls=[
            ft.Container(
                bgcolor=PRIMARY_VIOLET_TINT,
                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                border_radius=8,
                content=ft.Text(
                    f"Request ID: {editing_request.formatted_id if is_edit_mode and editing_request else 'Auto-generated on submit'}",
                    size=12,
                    weight=ft.FontWeight.W_600,
                    color=PRIMARY_VIOLET,
                ),
            ),
            ft.Container(
                bgcolor=ACCENT_ORANGE_TINT if is_edit_mode else "#F1F5F9",
                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                border_radius=8,
                content=ft.Text(
                    f"Created: {editing_request.created_at if is_edit_mode and editing_request else 'Auto-recorded UTC timestamp'}",
                    size=12,
                    weight=ft.FontWeight.W_500,
                    color=TEXT_PRIMARY if is_edit_mode else TEXT_MUTED,
                ),
            ),
        ],
    )

    form_content = ft.Column(
        spacing=16,
        controls=[
            meta_chips,
            error_banner,
            title_field,
            ft.Row(
                wrap=True,
                spacing=14,
                controls=[category_dropdown, priority_dropdown, status_dropdown],
            ),
            ft.Row(
                wrap=True,
                spacing=14,
                controls=[requester_field, contact_field],
            ),
            description_field,
            ft.Container(
                border=ft.Border.only(top=ft.BorderSide(1, BORDER_SUBTLE)),
                padding=ft.Padding.only(top=14),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.END,
                    spacing=12,
                    controls=[
                        ft.OutlinedButton(
                            content="Cancel",
                            icon=ft.Icons.CLOSE_ROUNDED,
                            on_click=lambda _: on_cancel(),
                        ),
                        ft.FilledButton(
                            content="Save Changes" if is_edit_mode else "Submit Service Request",
                            icon=ft.Icons.SAVE_ROUNDED
                            if is_edit_mode
                            else ft.Icons.SEND_ROUNDED,
                            bgcolor=PRIMARY_VIOLET,
                            color="#FFFFFF",
                            on_click=handle_submit,
                        ),
                    ],
                ),
            ),
        ],
    )

    card = build_section_card(
        title=f"Edit Request {editing_request.formatted_id}"
        if is_edit_mode and editing_request
        else "Create New Service Request",
        subtitle="Fields marked with * are mandatory. All data is validated before saving.",
        body=form_content,
    )

    return ft.Column(
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[card],
    )

