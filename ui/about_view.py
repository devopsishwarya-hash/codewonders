"""
================================================================================
MODULE: ui/about_view.py
PURPOSE:
    Permanent About & Credits page displaying project credits, CodeWonders
    programme details, a button to preview the welcome popup, and a safe
    System & Database Configuration summary (passwords masked).
================================================================================
"""

import flet as ft

from config.settings import settings
from ui.components import (
    ACCENT_ORANGE,
    BORDER_SUBTLE,
    PRIMARY_VIOLET,
    TEXT_MUTED,
    TEXT_PRIMARY,
    build_section_card,
)
from ui.welcome_dialog import build_developer_avatar, show_welcome_dialog_if_first_visit


def build_about_view(page: ft.Page, db_connected: bool) -> ft.Control:
    """
    PURPOSE:
        Render the permanent About, Credits, and Architecture Overview screen.
    """
    safe_summary = settings.get_safe_summary()

    config_rows = [
        ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(
                    key.replace("_", " ").title(),
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color=TEXT_MUTED,
                ),
                ft.Text(
                    value,
                    size=13,
                    weight=ft.FontWeight.W_500,
                    color=TEXT_PRIMARY,
                ),
            ],
        )
        for key, value in safe_summary.items()
    ]

    status_text = (
        "Connected and Healthy"
        if db_connected
        else "Connection Issue (Check Configuration)"
    )
    status_color = "#15803D" if db_connected else "#DC2626"

    credits_card = build_section_card(
        title="Developer & Programme Credits",
        subtitle="CodeWonders Tech LLP – Educational Reference Application",
        body=ft.Column(
            spacing=16,
            controls=[
                ft.Row(
                    spacing=20,
                    wrap=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        build_developer_avatar(size=120),
                        ft.Column(
                            expand=True,
                            spacing=6,
                            controls=[
                                ft.Text(
                                    "Made with ❤️ by [Developer Name / Student Development Team]",
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    color=TEXT_PRIMARY,
                                ),
                                ft.Text(
                                    "Designed and developed as part of the Industry Immersion & Career Launch Programme.",
                                    size=14,
                                    color=TEXT_MUTED,
                                ),
                                ft.Text(
                                    "Built with Python, Flet and TiDB. Guided by CodeWonders Tech LLP.",
                                    size=14,
                                    weight=ft.FontWeight.W_600,
                                    color=PRIMARY_VIOLET,
                                ),
                                ft.Text(
                                    "Tagline: Passion. Perfection. Prosperity.",
                                    size=13,
                                    italic=True,
                                    color=ACCENT_ORANGE,
                                ),
                                ft.Container(height=4),
                                ft.OutlinedButton(
                                    content="Preview Welcome Popup",
                                    icon=ft.Icons.OPEN_IN_NEW_ROUNDED,
                                    on_click=lambda _: show_welcome_dialog_if_first_visit(
                                        page, force=True
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        ),
    )

    system_card = build_section_card(
        title="System & Database Status",
        subtitle="Passwords and secrets are automatically masked for security.",
        body=ft.Column(
            spacing=10,
            controls=[
                ft.Container(
                    bgcolor="#F8FAFC",
                    border=ft.Border.all(1, BORDER_SUBTLE),
                    border_radius=10,
                    padding=12,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(
                                "Database Connectivity",
                                size=13,
                                weight=ft.FontWeight.W_600,
                                color=TEXT_MUTED,
                            ),
                            ft.Text(
                                status_text,
                                size=13,
                                weight=ft.FontWeight.BOLD,
                                color=status_color,
                            ),
                        ],
                    ),
                ),
                *config_rows,
            ],
        ),
    )

    return ft.Column(
        spacing=20,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[credits_card, system_card],
    )

