import asyncio
from datetime import datetime

import flet as ft

import focus
import pet
from pet_ui import STATE_MESSAGES

# ===== warna (samakan dengan desain Figma) =====
CARD_COLOR = "#4D5A48"
CARD_BORDER = "#5C6B57"
ACCENT = "#94BD83"
ON_ACCENT = "#1E281B"
TEXT_COLOR = "#FFFFFF"


def format_timer(seconds):
    """Detik -> 'MM:SS' (menit boleh lebih dari 59)."""
    seconds = max(0, int(seconds))
    return "%02d:%02d" % (seconds // 60, seconds % 60)


class FocusCard:
    """Kartu 'Waktu Fokus': angka timer + tombol Mulai/Akhiri. Hanya menampilkan."""

    def __init__(self, on_start=None, on_end=None):
        self._timer = ft.Text(
            "00:00",
            size=52,
            font_family="BebasNeue",
            color=TEXT_COLOR,
        )
        self.start_button = ft.Button(
            content=ft.Text(
                "Mulai Fokus",
                size=12,
                font_family="CalSans",
            ),
            on_click=on_start,
            style=ft.ButtonStyle(
                shape=ft.StadiumBorder(),
                elevation=0,
                bgcolor={
                    ft.ControlState.DEFAULT: ACCENT,
                    ft.ControlState.HOVERED: "#A3CA93",
                    ft.ControlState.DISABLED: "#6D8563",
                },
                color={
                    ft.ControlState.DEFAULT: ON_ACCENT,
                    ft.ControlState.DISABLED: "#33402E",
                },
                padding=ft.Padding.only(left=20, right=20, top=12, bottom=12),
            ),
        )
        self.end_button = ft.OutlinedButton(
            content=ft.Text(
                "Akhiri Fokus",
                size=12,
                font_family="CalSans",
            ),
            on_click=on_end,
            disabled=True,
            style=ft.ButtonStyle(
                shape=ft.StadiumBorder(),
                bgcolor="transparent",
                color={
                    ft.ControlState.DEFAULT: TEXT_COLOR,
                    ft.ControlState.DISABLED: "#D9FFFFFF",
                },
                side={
                    ft.ControlState.DEFAULT: ft.BorderSide(1, TEXT_COLOR),
                    ft.ControlState.DISABLED: ft.BorderSide(1, "#BFDCE3DA"),
                },
                padding=ft.Padding.only(left=20, right=20, top=12, bottom=12),
            ),
        )
        self.control = ft.Container(
            width=520,
            bgcolor=CARD_COLOR,
            border_radius=16,
            border=ft.Border.all(1, CARD_BORDER),
            padding=ft.Padding.only(left=22, right=22, top=12, bottom=8),
            shadow=ft.BoxShadow(
                blur_radius=10,
                spread_radius=1,
                color="#59000000",
                offset=ft.Offset(0, 4),
            ),
            content=ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(
                                "Waktu Fokus",
                                size=13,
                                font_family="CalSans",
                                color=TEXT_COLOR,
                            ),
                            self._timer,
                        ],
                        spacing=-6,
                        horizontal_alignment=ft.CrossAxisAlignment.START,
                    ),
                    ft.Row(
                        controls=[self.start_button, self.end_button],
                        spacing=12,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def show(self, seconds, running):
        self._timer.value = format_timer(seconds)
        self.start_button.disabled = running
        self.end_button.disabled = not running


class PetFocusController:
    """Menyambungkan data fokus, sinyal UI, pet, dan kartu fokus.

    Pemakaian di dashboard:
        controller = PetFocusController(page, data, ui_state, pet_view, focus_card)
        controller.start()   # menjalankan timer 1 detik

    Titik sambung untuk fitur lain:
      - controller.idle_message           : teks bubble saat Idle (mis. pengingat tenggat, dari tasks)
      - controller.on_rest_changed(bool)  : dipanggil saat state Rest mulai/berakhir (untuk banner istirahat)
      - controller.confirm_break()        : dipanggil tombol "Saya sudah istirahat"
      - ui_state["is_journaling"]         : diisi panel Jurnal
      - ui_state["task_completed_at"]     : diisi panel Tugas saat tugas MENJADI selesai
    """

    def __init__(self, page, data, ui_state, pet_view, focus_card, on_rest_changed=None):
        self.page = page
        self.data = data
        self.ui_state = ui_state
        self.pet_view = pet_view
        self.focus_card = focus_card
        self.on_rest_changed = on_rest_changed or (lambda is_rest: None)
        self.idle_message = STATE_MESSAGES["idle"]
        self._was_rest = False

        focus_card.start_button.on_click = self.on_start
        focus_card.end_button.on_click = self.on_end

    # ----- aksi dari tombol -----
    def on_start(self, e=None):
        focus.start_focus(self.data, datetime.now())
        self.refresh()

    def on_end(self, e=None):
        focus.end_focus(self.data, datetime.now())
        self.refresh()

    def confirm_break(self, e=None):
        focus.record_break(self.data, datetime.now())
        self.refresh()

    # ----- tampilan -----
    def refresh(self):
        now = datetime.now()
        focus.end_if_too_long(self.data, now)  # sesi lewat batas maksimum berhenti otomatis

        seconds = focus.get_focus_seconds(self.data, now)
        running = bool(self.data.get("focus", {}).get("is_running", False))
        state = pet.resolve_pet_state(self.data, self.ui_state, now)
        message = self.idle_message if state == "idle" else STATE_MESSAGES[state]

        self.focus_card.show(seconds, running)
        self.pet_view.show(state, message)

        is_rest = state == "rest"
        if is_rest != self._was_rest:
            self._was_rest = is_rest
            self.on_rest_changed(is_rest)

        self.page.update()

    async def _tick(self):
        while True:
            await asyncio.sleep(1)
            self.refresh()

    def start(self):
        """Tampilkan kondisi awal, lalu perbarui tiap detik."""
        self.refresh()
        self.page.run_task(self._tick)