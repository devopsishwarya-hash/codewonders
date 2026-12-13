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

    def labeled_field(label_text: str, control: ft.Control, expand: bool = False) -> ft.Column:
        """Render a clean, non-floating label above an input control."""
        return ft.Column(
            spacing=4,
            expand=expand,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Text(label_text, size=12, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                control,
            ],
        )

    title_field = ft.TextField(
        hint_text="e.g., Projector in Classroom 204 shows No Signal",
        value=editing_request.title if is_edit_mode else "",
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        focused_border_width=1.5,
        bgcolor="#FFFFFF",
        height=38,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
    )

    category_dropdown = ft.Dropdown(
        value=editing_request.category if is_edit_mode else VALID_CATEGORIES[0],
        options=[ft.DropdownOption(key=c, text=c) for c in VALID_CATEGORIES],
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        bgcolor="#FFFFFF",
        dense=True,
        menu_height=220,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        expand=True,
    )

    priority_dropdown = ft.Dropdown(
        value=editing_request.priority if is_edit_mode else "Medium",
        options=[ft.DropdownOption(key=p, text=p) for p in VALID_PRIORITIES],
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        bgcolor="#FFFFFF",
        dense=True,
        menu_height=220,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        expand=True,
    )

    status_dropdown = ft.Dropdown(
        value=editing_request.status if is_edit_mode else "Open",
        options=[ft.DropdownOption(key=s, text=s) for s in VALID_STATUSES],
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        bgcolor="#FFFFFF",
        dense=True,
        menu_height=220,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        expand=True,
    )

    requester_field = ft.TextField(
        hint_text="e.g., Prof. Ananya Sharma",
        value=editing_request.requester_name if is_edit_mode else "",
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        focused_border_width=1.5,
        bgcolor="#FFFFFF",
        height=38,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
    )

    contact_field = ft.TextField(
        hint_text="e.g., lab2@campus.edu or Ext. 204",
        value=editing_request.contact_information if is_edit_mode else "",
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        focused_border_width=1.5,
        bgcolor="#FFFFFF",
        height=38,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
    )

    description_field = ft.TextField(
        hint_text="Include building, room/lab number, and any error details...",
        value=editing_request.description if is_edit_mode else "",
        multiline=True,
        min_lines=3,
        max_lines=4,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        border_radius=8,
        border_color="#D0D5DD",
        focused_border_color=PRIMARY_VIOLET,
        focused_border_width=1.5,
        bgcolor="#FFFFFF",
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
        visible=is_edit_mode,
        wrap=True,
        spacing=10,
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
        spacing=12,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            meta_chips,
            error_banner,
            labeled_field("Request Title *", title_field),
            ft.Row(
                spacing=12,
                controls=[
                    labeled_field("Category *", category_dropdown, expand=True),
                    labeled_field("Priority *", priority_dropdown, expand=True),
                    labeled_field("Status *", status_dropdown, expand=True),
                ],
            ),
            ft.Row(
                spacing=12,
                controls=[
                    labeled_field("Requester Name *", requester_field, expand=True),
                    labeled_field("Contact Info (Optional)", contact_field, expand=True),
                ],
            ),
            labeled_field("Detailed Description *", description_field),
            ft.Container(
                border=ft.Border.only(top=ft.BorderSide(1, BORDER_SUBTLE)),
                padding=ft.Padding.only(top=12),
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

    card = ft.Container(
        bgcolor="#FFFFFF",
        border=ft.Border.all(1, BORDER_SUBTLE),
        border_radius=12,
        padding=ft.Padding.symmetric(horizontal=22, vertical=18),
        content=form_content,
    )

    return ft.Column(
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[card],
    )

