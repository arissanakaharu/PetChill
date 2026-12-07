import os

import flet as ft
import flet.canvas as cv

import pet

# ===== ukuran dan warna (samakan dengan desain Figma) =====
STAGE_SIZE = 340          # lebar area pet
STAGE_HEIGHT = 288        # tinggi area pet
PET_SIZE = 342            # ukuran gambar 432x432 (skala 19/24)
PET_ALT_SIZE = 304        # ukuran gambar 384x384 (skala 19/24 yang persis sama)
BUBBLE_MAX_WIDTH = 500    # lebar area bubble agar teks tidak mudah memaksa pindah baris
BUBBLE_SLOT_HEIGHT = 80   # tinggi tetap slot bubble agar posisi panda tidak bergeser
GLOW_COLOR = "#59465342"
PLATFORM_COLOR = "#465342"
HINT_BG_COLOR = "#6F8468"
HINT_TEXT_COLOR = "#0E140D"

# Titik jangkar posisi duduk panda (ukuran_kanvas, tengah_x_kaki, bawah_y_kaki)
# untuk setiap GIF dari pet.py (idle, listening, happy, rest) supaya badan & kaki
# panda tetap duduk diam di tempat yang sama persis seperti state "idle".
SPRITE_SCALE = PET_SIZE / 432
ANCHOR_X = STAGE_SIZE / 2
ANCHOR_BOTTOM_Y = 263

IMAGE_ANCHORS = {
    "pet_idle.gif":      (432, 215.5, 365),
    "listening.gif":     (384, 173.5, 347),
    "pet_listening.gif": (384, 173.5, 347),
    "happy.gif":         (384, 191.5, 347),
    "pet_happy.gif":     (384, 191.5, 347),
    "sleep.gif":         (384, 167.5, 347),
    "pet_rest.gif":      (384, 167.5, 347),
    "rest.gif":          (384, 167.5, 347),
}

STATE_MESSAGES = {
    "idle": "Halo, kamu lagi apa hari ini?",
    "listening": "Aku dengerin kokk. Coba tulis pelan-pelan...",
    "happy": "Satu tugas selesai. Pelan tapi pasti!",
    "rest": "Sudah cukup lama fokus. Jeda sebentar, yuk?",
}


def image_for_state(state):
    """Nama file GIF untuk state. Kalau file-nya tidak ada di assets/, pakai idle."""
    name = pet.get_pet_image(state)
    if os.path.exists(os.path.join("assets", name)):
        return name
    return pet.get_pet_image("idle")


def _layout_for_image(src):
    """Menghitung (size, left, top) agar posisi duduk panda selalu sejajar dengan idle."""
    canvas_size, paw_cx, paw_bottom = IMAGE_ANCHORS.get(
        src, IMAGE_ANCHORS["pet_idle.gif"]
    )
    size = round(canvas_size * SPRITE_SCALE)
    scale = size / canvas_size
    left = round(ANCHOR_X - paw_cx * scale)
    top = round(ANCHOR_BOTTOM_Y - paw_bottom * scale)
    return size, left, top


def _create_bubble_tail():
    """Segitiga penunjuk bubble ucapan mengarah ke bawah."""
    points = [
        cv.Path.MoveTo(2, 0),
        cv.Path.LineTo(22, 0),
        cv.Path.LineTo(12, 14),
        cv.Path.Close(),
    ]
    return ft.Container(
        margin=ft.Margin(top=-1, bottom=0, left=0, right=0),
        content=cv.Canvas(
            width=24,
            height=15,
            shapes=[
                cv.Path(
                    elements=points,
                    paint=ft.Paint(
                        color="#FFFFFF",
                        style=ft.PaintingStyle.FILL,
                    ),
                ),
                cv.Path(
                    elements=points,
                    paint=ft.Paint(
                        color="#000000",
                        stroke_width=2,
                        style=ft.PaintingStyle.STROKE,
                    ),
                ),
            ],
        ),
    )


class PetView:
    """Pet + bubble ucapan + petunjuk. Hanya menampilkan; tidak tahu soal data.

    Dipakai dashboard lewat `pet_view.control`. Menu bulat (Tugas, Mood, Jurnal)
    dibuka lewat callback `on_click` yang diberikan dashboard.
    """

    def __init__(self, on_click=None):
        self.state = None

        initial_src = image_for_state("idle")
        initial_size, initial_left, initial_top = _layout_for_image(initial_src)
        self._image = ft.Image(
            src=initial_src,
            width=initial_size,
            height=initial_size,
            fit=ft.BoxFit.CONTAIN,
        )
        glow = ft.Container(
            width=244,
            height=244,
            bgcolor=GLOW_COLOR,
            border_radius=122,
            border=ft.Border.all(1.5, "#33B8D8A8"),
            left=(STAGE_SIZE - 244) // 2,
            top=28,
            shadow=ft.BoxShadow(
                blur_radius=18,
                spread_radius=1,
                color="#2EFFFFFF",
                offset=ft.Offset(0, 0),
            ),
        )
        platform = ft.Container(
            width=250,
            height=46,
            bgcolor=PLATFORM_COLOR,
            border_radius=100,
            left=(STAGE_SIZE - 250) // 2,
            top=238,
        )
        self._pet_box = ft.Container(
            content=self._image,
            width=initial_size,
            height=initial_size,
            left=initial_left,
            top=initial_top,
            on_click=on_click,
        )
        stage = ft.Stack(
            width=STAGE_SIZE,
            height=STAGE_HEIGHT,
            controls=[glow, platform, self._pet_box],
        )

        self._bubble_text = ft.Text(
            STATE_MESSAGES["idle"],
            size=13,
            font_family="CalSans",
            weight=ft.FontWeight.BOLD,
            color="#000000",
            text_align=ft.TextAlign.CENTER,
        )
        bubble_box = ft.Container(
            content=self._bubble_text,
            bgcolor="#FFFFFF",
            border_radius=16,
            border=ft.Border.all(2, "#000000"),
            padding=ft.Padding.only(left=32, right=32, top=8, bottom=8),
            shadow=ft.BoxShadow(
                blur_radius=8,
                spread_radius=0,
                color="#4D000000",
                offset=ft.Offset(0, 3),
            ),
        )
        bubble = ft.Column(
            controls=[bubble_box, _create_bubble_tail()],
            spacing=0,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
        bubble_slot = ft.Container(
            content=bubble,
            width=BUBBLE_MAX_WIDTH,
            height=BUBBLE_SLOT_HEIGHT,
            alignment=ft.Alignment.BOTTOM_CENTER,
            margin=ft.Margin(top=0, bottom=-14, left=0, right=0),
        )

        hint = ft.Container(
            content=ft.Text(
                "Ketuk pet untuk membuka menu",
                size=12,
                font_family="CalSans",
                color=HINT_TEXT_COLOR,
                text_align=ft.TextAlign.CENTER,
            ),
            bgcolor=HINT_BG_COLOR,
            border_radius=8,
            padding=ft.Padding.only(left=14, right=14, top=5, bottom=5),
            margin=ft.Margin(top=10, bottom=0, left=0, right=0),
            shadow=ft.BoxShadow(
                blur_radius=6,
                spread_radius=0,
                color="#55000000",
                offset=ft.Offset(0, 3),
            ),
        )

        self.control = ft.Column(
            controls=[bubble_slot, stage, hint],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0,
            tight=True,
        )

    def show(self, state, message):
        """Mengatur gambar dan teks bubble. Pemanggil yang memanggil page.update()."""
        if state != self.state:
            self.state = state
            src = image_for_state(state)
            size, left, top = _layout_for_image(src)
            self._image.src = src  # hanya diganti jika berubah, supaya GIF tidak berkedip
            self._image.width = size
            self._image.height = size
            self._pet_box.width = size
            self._pet_box.height = size
            self._pet_box.left = left
            self._pet_box.top = top
        self._bubble_text.value = message