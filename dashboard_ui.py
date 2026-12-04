import flet as ft

def create_dashboard():

    pet_decoration = ft.Stack(
        width=400,
        height=400,
        alignment=ft.Alignment.CENTER,
        controls=[
            ft.Container(
                width=270,
                height=270,
                bgcolor="#465342",
                border_radius=200,
                opacity=0.3,
                shadow=ft.BoxShadow(
                    blur_radius=8,
                    spread_radius=5,
                    color="#80FFFFFF",
                    offset=ft.Offset(0,0),
                )
            ),
            ft.Container(
                width=260,
                height=55,
                bgcolor="#465342",
                border_radius=100,
                top=280,
                left=70,
            ),
        ],
    )

    content = ft.Column(
        controls=[
            ft.Container(
                content=ft.Text(
                    "Deadline reminder",
                    color="#000000",
                    text_align=ft.TextAlign.CENTER,
                    weight=ft.FontWeight.BOLD,
                ),
                margin=ft.Margin(top=0, bottom=-20, left=0, right=0),
                bgcolor="#FFFFFF",
                padding=10,
                border_radius=20,
                border=ft.Border.all(4, "#000000"),
                width=300,
                shadow=ft.BoxShadow(
                    blur_radius=8,
                    spread_radius=2,
                    color="#80000000",
                    offset=ft.Offset(4,4),
                )
            ),
            ft.Column(
                controls=[
                    ft.Stack(
                        width=400,
                        height=400,
                        alignment=ft.Alignment.CENTER,
                        controls=[
                            pet_decoration,
                            ft.Image(
                                src="pet_idle.gif",
                                width=400,
                                height=400,
                                margin=ft.Margin(top=-40, bottom=0, left=0, right=0),
                            ),
                        ],
                    ),
                    ft.Container(
                        ft.Text(
                            "Ketuk pet untuk membuka menu",
                            color="#000000",
                            size=12,
                            text_align=ft.TextAlign.CENTER,
                            weight=ft.FontWeight.BOLD,
                        ),
                        bgcolor="#6F8468",
                        padding=7,
                        border_radius=10,
                        shadow=ft.BoxShadow(
                            blur_radius=8,
                            spread_radius=2,
                            color="#80000000",
                            offset=ft.Offset(4,4),
                        ),
                    ),
                ],
                spacing=-50,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text(
                                    "Waktu Fokus",
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    "00:00",
                                    size=30,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ],
                            spacing=5,
                            horizontal_alignment=ft.CrossAxisAlignment.START,
                        ),
                        ft.Row(
                            controls=[
                                ft.Button(
                                    content=ft.Text(
                                        "Mulai Fokus",
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    style=ft.ButtonStyle(
                                        color="#313E2D",
                                        bgcolor="#92BC83"
                                    ),
                                ),
                                ft.Button(
                                    content=ft.Text(
                                        "Akhiri Fokus",
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    style=ft.ButtonStyle(
                                        color="#FFFFFF",
                                        bgcolor="transparent",
                                        side=ft.BorderSide(
                                            width=1,
                                            color="#FFFFFF",
                                        ),
                                    ),
                                ),
                            ],
                            spacing=10,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                margin=ft.Margin(top=30, bottom=0, left=0, right=0),
                bgcolor="#4C5A47",
                padding=10,
                border_radius=20,
                width=600,
                shadow=ft.BoxShadow(
                    blur_radius=8,
                    spread_radius=2,
                    color="#80000000",
                    offset=ft.Offset(4,4),
                ),
            ),
        ],
        spacing=5,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    background_pattern = ft.GridView(
        expand=True,
        max_extent=80,
        child_aspect_ratio=1,
        spacing=5,
        run_spacing=5,
        controls=[
            ft.Image(
                src="Bamboo-outline-64x64px.png",
                width=64,
                height=64,
                opacity=0.4,
            )
            for _ in range(200)
        ],
    )

    dashboard = ft.Container(
        content=ft.Stack(
            expand=True,
            controls=[
                background_pattern,
                ft.Container(
                    content=content,
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                ),
            ],
        ),
        expand=True,
        width=float("inf"),
        bgcolor="#313E2D",
        padding=20,
    )

    return dashboard