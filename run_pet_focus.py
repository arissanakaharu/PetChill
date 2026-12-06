"""Halaman uji sementara untuk bagian pet + fokus. JANGAN di-commit.

Jalankan:
    docker compose run --rm --service-ports petchill python run_pet_focus.py
Lalu buka http://localhost:8000
"""
from datetime import datetime

import flet as ft

import focus
from dashboard_ui import BG_COLOR, create_dashboard
from focus_ui import ACCENT, ON_ACCENT, FocusCard, PetFocusController
from pet_ui import PetView


def main(page: ft.Page):
    page.title = "PetChill - tes pet + fokus"
    page.bgcolor = BG_COLOR
    page.padding = 0
    page.fonts = {
        "CalSans": "fonts/CalSansVF.ttf",
        "BebasNeue": "fonts/BebasNeue-Regular.ttf",
    }
    page.theme = ft.Theme(font_family="CalSans")

    data = focus.reset_focus_on_launch({})
    ui_state = {"is_journaling": False, "task_completed_at": None}

    pet_view = PetView(on_click=lambda e: print("pet diklik -> buka menu bulat"))
    focus_card = FocusCard()
    break_button = ft.Button(
        content=ft.Text("Saya sudah istirahat", size=12, font_family="CalSans"),
        visible=False,
        style=ft.ButtonStyle(
            shape=ft.StadiumBorder(),
            bgcolor=ACCENT,
            color=ON_ACCENT,
        ),
    )

    controller = PetFocusController(
        page, data, ui_state, pet_view, focus_card,
        on_rest_changed=lambda is_rest: setattr(break_button, "visible", is_rest),
    )
    break_button.on_click = controller.confirm_break

    # ----- tombol uji (hanya di halaman ini) -----
    def test_happy(e):
        ui_state["task_completed_at"] = datetime.now()
        controller.refresh()

    def test_listening(e):
        ui_state["is_journaling"] = not ui_state["is_journaling"]
        controller.refresh()

    test_row = ft.Row(
        [
            ft.OutlinedButton(
                content=ft.Text("Tes: tugas selesai", size=11, color="#FFFFFF"),
                on_click=test_happy,
                style=ft.ButtonStyle(side=ft.BorderSide(1, "#80FFFFFF")),
            ),
            ft.OutlinedButton(
                content=ft.Text("Tes: jurnal buka/tutup", size=11, color="#FFFFFF"),
                on_click=test_listening,
                style=ft.ButtonStyle(side=ft.BorderSide(1, "#80FFFFFF")),
            ),
        ],
        alignment=ft.MainAxisAlignment.CENTER,
    )

    page.add(
        create_dashboard(
            pet_view=pet_view,
            focus_card=focus_card,
            extra_controls=[break_button, test_row],
        )
    )
    controller.start()


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")