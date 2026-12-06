import flet as ft

from focus_ui import FocusCard
from pet_ui import PetView

BG_COLOR = "#313E2D"


def create_background_pattern():
    return ft.GridView(
        expand=True,
        max_extent=88,
        child_aspect_ratio=1,
        spacing=10,
        run_spacing=10,
        padding=0,
        controls=[
            ft.Image(
                src="Bamboo-outline-64x64px.png",
                width=64,
                height=64,
                opacity=0.35,
                fit=ft.BoxFit.CONTAIN,
            )
            for _ in range(300)
        ],
    )


def create_dashboard(pet_view=None, focus_card=None, extra_controls=None):
    pet_view = pet_view or PetView()
    focus_card = focus_card or FocusCard()

    controls = [pet_view.control, focus_card.control]
    if extra_controls:
        controls.extend(extra_controls)

    content = ft.Column(
        controls=controls,
        spacing=24,
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    dashboard = ft.Container(
        content=ft.Stack(
            expand=True,
            controls=[
                create_background_pattern(),
                ft.Container(
                    content=content,
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                    padding=20,
                ),
            ],
        ),
        expand=True,
        width=float("inf"),
        bgcolor=BG_COLOR,
        padding=0,
    )

    return dashboard