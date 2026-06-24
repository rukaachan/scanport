import flet as ft

from .theme import COLORS


def card(content: ft.Control) -> ft.Container:
    return ft.Container(content=content, bgcolor=COLORS["surface"], border_radius=18, padding=18)


def heading(text: str, size=20) -> ft.Text:
    return ft.Text(text, size=size, weight=ft.FontWeight.BOLD, color=COLORS["text"])


def muted(text: str) -> ft.Text:
    return ft.Text(text, color=COLORS["muted"])
