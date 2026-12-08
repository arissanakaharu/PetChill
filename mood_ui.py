import flet as ft

MOOD_UI_OPTIONS = (
    ("happy", "Senang"),
    ("okay", "Biasa aja"),
    ("tired", "Lelah"),
    ("stressed", "Stres"),
)

MOOD_UI_LABELS = dict(MOOD_UI_OPTIONS)


def create_mood_menu(on_close, on_select_mood, on_get_mood, on_get_greeting):
    mood_buttons = {}

    greeting_status = ft.Text(
        size=12,
        color="#D6E3D0",
    )
    greeting_text = ft.Text(
        size=14,
        color="#FFFFFF",
    )

    greeting_card = ft.Container(
        width=float("inf"),
        bgcolor="#313E2D",
        border=ft.Border.all(1, "#92BC83"),
        border_radius=14,
        padding=12,
        content=ft.Column(
            controls=[greeting_status, greeting_text],
            spacing=4,
        ),
    )

    def refresh_mood_ui(update_ui=True):
        current = on_get_mood()

        for key, btn in mood_buttons.items():
            is_selected = key == current
            btn.bgcolor = "#92BC83" if is_selected else "#FFFFFF"
            btn.border = ft.Border.all(
                2 if is_selected else 1.5,
                "#FFFFFF" if is_selected else "#92BC83",
            )
            btn.content.color = "#1E221C" if is_selected else "#313E2D"

        if current in MOOD_UI_LABELS:
            greeting_status.value = f"Mood saat ini: {MOOD_UI_LABELS[current]}"
        else:
            greeting_status.value = "Belum memilih mood (opsional)"

        greeting_text.value = on_get_greeting()

        if update_ui:
            mood_grid.update()
            greeting_card.update()

    def handle_select(mood_key):
        current = on_get_mood()
        new_value = None if current == mood_key else mood_key
        on_select_mood(new_value)
        refresh_mood_ui()

    for key, label in MOOD_UI_OPTIONS:
        mood_buttons[key] = ft.Container(
            expand=True,
            height=44,
            bgcolor="#FFFFFF",
            border=ft.Border.all(1.5, "#92BC83"),
            border_radius=20,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                label,
                size=15,
                weight=ft.FontWeight.BOLD,
                color="#313E2D",
                text_align=ft.TextAlign.CENTER,
            ),
            on_click=lambda e, k=key: handle_select(k),
        )

    mood_grid = ft.Column(
        controls=[
            ft.Row(
                controls=[mood_buttons["happy"], mood_buttons["okay"]],
                spacing=10,
            ),
            ft.Row(
                controls=[mood_buttons["tired"], mood_buttons["stressed"]],
                spacing=10,
            ),
        ],
        spacing=10,
    )

    mood_menu = ft.Container(
        width=320,
        expand=True,
        bgcolor="#263329",
        border=ft.Border.all(1, "#92BC83"),
        border_radius=ft.BorderRadius.only(
            top_left=30,
            bottom_left=30,
        ),
        padding=14,
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.CLOSE,
                            icon_color="#FFFFFF",
                            on_click=on_close,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text("Menu Pet", size=12, color="#D6E3D0"),
                                ft.Text(
                                    "Mood",
                                    size=30,
                                    weight=ft.FontWeight.BOLD,
                                    color="#FFFFFF",
                                ),
                            ],
                            spacing=0,
                            horizontal_alignment=ft.CrossAxisAlignment.END,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Divider(color="#92BC83"),
                ft.Text(
                    "Bagaimana Perasaanmu sekarang?",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color="#FFFFFF",
                ),
                mood_grid,
                ft.Container(height=4),
                greeting_card,
            ],
            spacing=12,
            expand=True,
        ),
    )

    refresh_mood_ui(update_ui=False)
    return mood_menu
