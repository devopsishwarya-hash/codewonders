"""
================================================================================
MODULE: ui/welcome_dialog.py
PURPOSE:
    Displays the Developer Credit welcome popup once per browser session when
    a user opens the Campus Helpdesk web application.

FLET CONCEPTS DEMONSTRATED:
    - AlertDialog (modal popup window)
    - Session Storage (page.session.store) to remember whether the popup was
      already shown during the current browser visit
    - Image control with graceful fallback (`error_content`) in case the image
      file is temporarily missing
================================================================================
"""

from pathlib import Path
import flet as ft

from config.settings import BASE_DIR
from ui.components import (
    ACCENT_ORANGE,
    ACCENT_ORANGE_TINT,
    PRIMARY_VIOLET,
    PRIMARY_VIOLET_TINT,
    TEXT_MUTED,
    TEXT_PRIMARY,
)


PLACEHOLDER_IMAGE_REL = "images/developer_placeholder.jpg"


def build_developer_avatar(size: int = 132) -> ft.Control:
    """
    PURPOSE:
        Build the developer/team photograph widget with a graceful fallback
        if the image file is unavailable on disk.
    """
    asset_path: Path = BASE_DIR / "assets" / PLACEHOLDER_IMAGE_REL

    fallback_widget = ft.Container(
        width=size,
        height=size,
        border_radius=size // 2,
        bgcolor=PRIMARY_VIOLET_TINT,
        border=ft.Border.all(3, ACCENT_ORANGE),
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=4,
            controls=[
                ft.Icon(ft.Icons.GROUPS_ROUNDED, size=44, color=PRIMARY_VIOLET),
                ft.Text(
                    "Team Photo",
                    size=11,
                    weight=ft.FontWeight.W_600,
                    color=PRIMARY_VIOLET,
                ),
            ],
        ),
    )

    if not asset_path.exists():
        return fallback_widget

    return ft.Container(
        width=size,
        height=size,
        border_radius=size // 2,
        border=ft.Border.all(3, ACCENT_ORANGE),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=ft.Image(
            src=PLACEHOLDER_IMAGE_REL,
            width=size,
            height=size,
            fit=ft.BoxFit.COVER,
            error_content=fallback_widget,
        ),
    )


def show_welcome_dialog_if_first_visit(page: ft.Page, force: bool = False) -> None:
    """
    PURPOSE:
        Show the CodeWonders Developer Credit popup on the user's first visit
        in the current browser session.

    INPUT:
        page: Active Flet Page for the user's browser session.
        force: If True, opens the popup even if it was already shown (useful
               for the "Preview Welcome Popup" button on the About page).
    """
    already_shown = page.session.store.get("welcome_shown") is True
    if already_shown and not force:
        return

    page.session.store.set("welcome_shown", True)

    def close_dialog(_: ft.ControlEvent) -> None:
        page.pop_dialog()

    dialog = ft.AlertDialog(
        modal=True,
        bgcolor="#FFFFFF",
        shape=ft.RoundedRectangleBorder(radius=18),
        content_padding=ft.Padding.all(24),
        content=ft.Container(
            width=440,
            content=ft.Column(
                tight=True,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
                controls=[
                    ft.Container(
                        bgcolor=ACCENT_ORANGE_TINT,
                        padding=ft.Padding.symmetric(horizontal=12, vertical=5),
                        border_radius=999,
                        content=ft.Text(
                            "CODEWONDERS TECH LLP",
                            size=11,
                            weight=ft.FontWeight.BOLD,
                            color=ACCENT_ORANGE,
                        ),
                    ),
                    build_developer_avatar(size=132),
                    ft.Text(
                        "Made with ❤️ by [Developer Name / Student Development Team]",
                        size=17,
                        weight=ft.FontWeight.BOLD,
                        color=TEXT_PRIMARY,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text(
                        "Designed and developed as part of the Industry Immersion & Career Launch Programme.",
                        size=13,
                        color=TEXT_MUTED,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Container(
                        bgcolor="#F8FAFC",
                        border=ft.Border.all(1, "#E2E8F0"),
                        border_radius=12,
                        padding=12,
                        width=400,
                        content=ft.Column(
                            spacing=4,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Text(
                                    "Built with Python, Flet and TiDB.",
                                    size=13,
                                    weight=ft.FontWeight.W_600,
                                    color=PRIMARY_VIOLET,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Text(
                                    "Guided by CodeWonders Tech LLP.",
                                    size=13,
                                    color=TEXT_PRIMARY,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Text(
                                    "Passion. Perfection. Prosperity.",
                                    size=12,
                                    italic=True,
                                    color=ACCENT_ORANGE,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                            ],
                        ),
                    ),
                ],
            ),
        ),
        actions_alignment=ft.MainAxisAlignment.CENTER,
        actions=[
            ft.FilledButton(
                content="Continue to Helpdesk",
                icon=ft.Icons.ARROW_FORWARD_ROUNDED,
                bgcolor=PRIMARY_VIOLET,
                color="#FFFFFF",
                on_click=close_dialog,
            )
        ],
    )
    page.show_dialog(dialog)

