import os

import flet as ft
import flet.canvas as cv

import pet

# ===== ukuran dan warna (samakan dengan desain Figma) =====
STAGE_SIZE = 340      # lebar area pet
STAGE_HEIGHT = 272    # tinggi area pet
PET_SIZE = 340        # ukuran gambar pet_idle (432x432)
PET_ALT_SIZE = 302    # ukuran gambar state lain (384x384) agar skala piksel sama
GLOW_COLOR = "#59465342"
PLATFORM_COLOR = "#465342" 
HINT_BG_COLOR = "#6F8468"
HINT_TEXT_COLOR = "#0E140D"

STATE_MESSAGES = {
    "idle": "Pelan-pelan saja ya.",
    "listening": "Aku dengerin. Tulis pelan-pelan saja.",
    "happy": "Satu tugas selesai. Pelan tapi pasti!",
    "rest": "Sudah cukup lama fokus. Jeda sebentar, yuk?",
}


def image_for_state(state):
    """Nama file GIF untuk state. Kalau file-nya tidak ada di assets/, pakai idle."""
    name = pet.get_pet_image(state)
    if os.path.exists(os.path.join("assets", name)):
        return name
    return pet.get_pet_image("idle")


def _size_for_image(src):
    return PET_SIZE if src == "pet_idle.gif" else PET_ALT_SIZE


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
        initial_size = _size_for_image(initial_src)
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
            top=12,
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
            top=222,
        )
        pet_click = ft.Container(
            content=self._image,
            width=PET_SIZE,
            height=PET_SIZE,
            alignment=ft.Alignment.CENTER,
            left=0,
            top=-42,
            on_click=on_click,
        )
        stage = ft.Stack(
            width=STAGE_SIZE,
            height=STAGE_HEIGHT,
            controls=[glow, platform, pet_click],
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
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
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
            controls=[bubble, stage, hint],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0,
        )

    def show(self, state, message):
        """Mengatur gambar dan teks bubble. Pemanggil yang memanggil page.update()."""
        if state != self.state:
            self.state = state
            src = image_for_state(state)
            size = _size_for_image(src)
            self._image.src = src  # hanya diganti jika berubah, supaya GIF tidak berkedip
            self._image.width = size
            self._image.height = size
        self._bubble_text.value = message