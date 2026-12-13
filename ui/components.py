"""
================================================================================
MODULE: ui/components.py
PURPOSE:
    Provides the CodeWonders visual design system (colors, badges, metric
    cards, breakdown bars, and toast notifications) reused across all UI pages.

WHY THIS FILE EXISTS:
    Instead of repeating styling code on every screen, reusable UI helper
    functions keep the interface consistent, clean, and easy for beginners to
    understand and modify in one place.

FLET CONCEPTS DEMONSTRATED:
    - Controls (Container, Text, Icon, Row, Column, ProgressBar, SnackBar)
    - Styling (BorderRadius, Padding, Border, BoxShadow)
    - Reusable Component Factory Functions
================================================================================
"""

import flet as ft


# ------------------------------------------------------------------------------
# CodeWonders Brand & Neutral Design Tokens
# ------------------------------------------------------------------------------
PRIMARY_VIOLET = "#6D28D9"
PRIMARY_VIOLET_DARK = "#4C1D95"
PRIMARY_VIOLET_TINT = "#EDE9FE"

ACCENT_ORANGE = "#F97316"
ACCENT_ORANGE_DARK = "#C2410C"
ACCENT_ORANGE_TINT = "#FFEDD5"

BG_PAGE = "#F8FAFC"
BG_CARD = "#FFFFFF"
BORDER_SUBTLE = "#E2E8F0"
TEXT_PRIMARY = "#0F172A"
TEXT_MUTED = "#64748B"

STATUS_STYLES: dict[str, tuple[str, str]] = {
    "Open": ("#1D4ED8", "#DBEAFE"),
    "In Progress": ("#C2410C", "#FFEDD5"),
    "Resolved": ("#15803D", "#DCFCE7"),
    "Closed": ("#475569", "#F1F5F9"),
}

PRIORITY_STYLES: dict[str, tuple[str, str]] = {
    "Low": ("#475569", "#F1F5F9"),
    "Medium": ("#0369A1", "#E0F2FE"),
    "High": ("#C2410C", "#FFEDD5"),
    "Critical": ("#B91C1C", "#FEE2E2"),
}


def show_toast(page: ft.Page, message: str, is_error: bool = False) -> None:
    """
    PURPOSE:
        Display a clean bottom notification banner (SnackBar) in Flet.

    FLET CONCEPT:
        In Flet 1.x, SnackBar is a DialogControl shown via page.show_dialog().
    """
    snack = ft.SnackBar(
        content=ft.Text(
            message,
            color="#FFFFFF",
            weight=ft.FontWeight.W_500,
        ),
        bgcolor="#DC2626" if is_error else "#15803D",
        duration=3500,
    )
    page.show_dialog(snack)


def build_pill_badge(
    label: str,
    text_color: str,
    bg_color: str,
    show_dot: bool = True,
) -> ft.Container:
    """
    PURPOSE:
        Create a rounded status or priority pill badge.
    """
    controls: list[ft.Control] = []
    if show_dot:
        controls.append(
            ft.Container(
                width=7,
                height=7,
                border_radius=999,
                bgcolor=text_color,
            )
        )
    controls.append(
        ft.Text(
            label,
            size=12,
            weight=ft.FontWeight.W_600,
            color=text_color,
        )
    )
    return ft.Container(
        content=ft.Row(controls=controls, spacing=6, tight=True),
        bgcolor=bg_color,
        padding=ft.Padding.symmetric(horizontal=10, vertical=5),
        border_radius=999,
    )


def build_status_badge(status: str) -> ft.Container:
    """Return a color-coded badge for a service request status."""
    text_color, bg_color = STATUS_STYLES.get(status, ("#475569", "#F1F5F9"))
    return build_pill_badge(status, text_color, bg_color)


def build_priority_badge(priority: str) -> ft.Container:
    """Return a color-coded badge for a service request priority."""
    text_color, bg_color = PRIORITY_STYLES.get(priority, ("#475569", "#F1F5F9"))
    return build_pill_badge(priority, text_color, bg_color)


def build_stat_card(
    title: str,
    value: int,
    subtitle: str,
    icon: ft.IconData,
    accent_color: str,
    bg_tint: str,
) -> ft.Container:
    """
    PURPOSE:
        Render a clean Dashboard KPI summary card.

    INPUT:
        title: Label such as 'Total Requests'.
        value: Numeric count calculated from the database.
        subtitle: Short helper caption.
        icon: Material icon shown in the tinted badge.
        accent_color: Hex color for icon & accent bar.
        bg_tint: Soft pastel background for the icon badge.
    """
    return ft.Container(
        bgcolor=BG_CARD,
        border=ft.Border.all(1, BORDER_SUBTLE),
        border_radius=8,
        padding=ft.Padding.symmetric(horizontal=10, vertical=8),
        expand=True,
        min_width=130,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Container(
                            width=26,
                            height=26,
                            border_radius=6,
                            bgcolor=bg_tint,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(icon, color=accent_color, size=15),
                        ),
                        ft.Text(
                            title,
                            size=12,
                            weight=ft.FontWeight.W_600,
                            color=TEXT_MUTED,
                        ),
                    ],
                ),
                ft.Text(
                    str(value),
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=TEXT_PRIMARY,
                ),
            ],
        ),
    )


def build_section_card(
    title: str,
    body: ft.Control,
    subtitle: str = "",
    trailing: ft.Control | None = None,
) -> ft.Container:
    """
    PURPOSE:
        Wrap any section (chart breakdown, table, form) inside a consistent white
        card with clean padding and subtle border.
    """
    header_left: list[ft.Control] = [
        ft.Text(title, size=16, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY)
    ]
    if subtitle:
        header_left.append(ft.Text(subtitle, size=12, color=TEXT_MUTED))

    header_controls: list[ft.Control] = [
        ft.Column(spacing=2, controls=header_left, expand=True)
    ]
    if trailing is not None:
        header_controls.append(trailing)

    return ft.Container(
        bgcolor=BG_CARD,
        border=ft.Border.all(1, BORDER_SUBTLE),
        border_radius=14,
        padding=20,
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Row(
                    controls=header_controls,
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Divider(height=1, color=BORDER_SUBTLE),
                body,
            ],
        ),
    )


def build_summary_bar_row(
    label: str,
    count: int,
    total: int,
    bar_color: str,
) -> ft.Column:
    """
    PURPOSE:
        Render a clean horizontal progress bar row for Dashboard summaries
        (Status, Priority, Category) without needing external charting libraries.
    """
    ratio = (count / total) if total > 0 else 0.0
    percent_text = f"{int(round(ratio * 100))}%"
    return ft.Column(
        spacing=3,
        controls=[
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text(label, size=12, weight=ft.FontWeight.W_500, color=TEXT_PRIMARY),
                    ft.Text(
                        f"{count} ({percent_text})",
                        size=11,
                        weight=ft.FontWeight.W_600,
                        color=TEXT_MUTED,
                    ),
                ],
            ),
            ft.ProgressBar(
                value=ratio,
                color=bar_color,
                bgcolor="#F1F5F9",
                border_radius=6,
                height=6,
            ),
        ],
    )

