"""Shared UI theme and components used by the active pages."""

import customtkinter as ctk


THEME_COLORS = {
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "success": "#16A34A",
    "danger": "#DC2626",
    "warning": "#D97706",

    "light": {
        "background": "#F3F5F8",
        "surface": "#FFFFFF",
        "sidebar": "#E7EBF0",
        "text": "#202938",
        "muted": "#687386",
        "border": "#E0E5EC",
        "input": "#F8FAFC",
    },

    "dark": {
        "background": "#0B1220",
        "surface": "#182437",
        "sidebar": "#111827",
        "text": "#F8FAFC",
        "muted": "#AAB6C8",
        "border": "#2B3A50",
        "input": "#111C2E",
    }
}


def apply_theme(mode="light"):
    """Apply application appearance mode."""

    mode = mode.lower()

    if mode not in ("light", "dark"):
        mode = "light"

    ctk.set_appearance_mode(mode)


def create_label(
    parent,
    text,
    size=13,
    weight="normal",
    color=None,
    **kwargs
):
    """Create a consistent label."""

    if color is None:
        color = (
            THEME_COLORS["light"]["text"],
            THEME_COLORS["dark"]["text"]
        )

    return ctk.CTkLabel(
        parent,
        text=text,
        font=("Segoe UI", size, weight),
        text_color=color,
        **kwargs
    )


def create_title(parent, text, size=26):
    """Create a page title."""

    return create_label(
        parent,
        text,
        size=size,
        weight="bold",
        anchor="w"
    )


def create_subtitle(parent, text):
    """Create a page description."""

    return create_label(
        parent,
        text,
        size=12,
        color=(
            THEME_COLORS["light"]["muted"],
            THEME_COLORS["dark"]["muted"]
        ),
        anchor="w"
    )


def create_card(parent, title_text=None, **kwargs):
    """Create a reusable content card."""

    frame = ctk.CTkFrame(
        parent,
        corner_radius=16,
        border_width=1,
        border_color=(
            THEME_COLORS["light"]["border"],
            THEME_COLORS["dark"]["border"]
        ),
        fg_color=(
            THEME_COLORS["light"]["surface"],
            THEME_COLORS["dark"]["surface"]
        ),
        **kwargs
    )

    if title_text:
        create_label(
            frame,
            title_text,
            size=15,
            weight="bold"
        ).pack(
            anchor="w",
            padx=14,
            pady=(12, 7)
        )

    return frame


def create_button(
    parent,
    text,
    command,
    width=110,
    style="primary",
    **kwargs
):
    """Create a reusable button with selectable style."""

    styles = {
        "primary": {
            "fg_color": THEME_COLORS["primary"],
            "hover_color": THEME_COLORS["primary_hover"],
            "text_color": "#FFFFFF",
        },

        "success": {
            "fg_color": THEME_COLORS["success"],
            "hover_color": "#15803D",
            "text_color": "#FFFFFF",
        },

        "danger": {
            "fg_color": THEME_COLORS["danger"],
            "hover_color": "#B91C1C",
            "text_color": "#FFFFFF",
        },

        "warning": {
            "fg_color": THEME_COLORS["warning"],
            "hover_color": "#B45309",
            "text_color": "#FFFFFF",
        },

        "secondary": {
            "fg_color": ("#E2E8F0", "#334155"),
            "hover_color": ("#CBD5E1", "#475569"),
            "text_color": ("#334155", "#F8FAFC"),
        }
    }

    selected_style = styles.get(
        style,
        styles["primary"]
    )

    for key, value in selected_style.items():
        kwargs.setdefault(key, value)

    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width,
        height=38,
        corner_radius=10,
        font=("Segoe UI", 12, "bold"),
        **kwargs
    )


def create_scroll_page(parent):
    """Create a standard scrollable page."""

    frame = ctk.CTkScrollableFrame(
        parent,
        fg_color="transparent",
        scrollbar_button_color=("#C8D0DA", "#475569"),
        scrollbar_button_hover_color=("#9AA8BA", "#64748B")
    )

    frame.pack(
        fill="both",
        expand=True,
        padx=24,
        pady=20
    )

    return frame
