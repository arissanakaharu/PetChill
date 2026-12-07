import flet as ft

from datetime import datetime

def format_journal_date(date_string):
    date = datetime.strptime(date_string, "%d-%m-%Y %H:%M")

    months = [
        "Januari", "Februari", "Maret", "April",
        "Mei", "Juni", "Juli", "Agustus",
        "September", "Oktober", "November", "Desember"
    ]

    return f"{date.day} {months[date.month - 1]} {date.year} {date:%H:%M}"


def create_journal_menu(on_close, on_save, on_get_journals, on_delete):

    # Memperbarui daftar jurnal
    def refresh_journal_list(update_ui=True):
        journals = on_get_journals()
        journal_list.controls.clear()

        if not journals:
            journal_list.controls.append(
                ft.Text(
                    "Belum ada jurnal. Yuk, mulai menulis!",
                    color="#FFFFFF",
                    size=13,
                )
            )

        else:
            for journal in journals:
                journal_id = journal["id"]

                journal_card = ft.Container(
                    content=ft.Column(
                        controls=[
                            # Header: ikon sampah dan tanggal
                            ft.Row(
                                controls=[
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE_OUTLINE,
                                        icon_color="#263329",
                                        icon_size=20,
                                        tooltip="Hapus jurnal",
                                        on_click=lambda e, jid=journal_id: delete_entry(jid),
                                    ),
                                    ft.Text(
                                        format_journal_date(journal["created_at"]),
                                        size=13,
                                        weight=ft.FontWeight.BOLD,
                                        color="#263329",
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),

                            # Garis pembatas
                            ft.Divider(
                                height=1,
                                thickness=2,
                                color="#6F8468",
                            ),

                            # Isi jurnal
                            ft.Text(
                                journal["content"],
                                size=18,
                                color="#202820",
                                selectable=True,
                            ),
                        ],
                        spacing=3,
                    ),
                    bgcolor="#FFFFFF",
                    padding=10,
                    border=ft.Border.all(3, "#829C75"),
                    border_radius=15,
                )

                journal_list.controls.append(journal_card)

        if update_ui:
            journal_list.update()

    # Menghapus jurnal
    def delete_entry(journal_id):
        on_delete(journal_id)
        refresh_journal_list()

    # Menyimpan jurnal
    def save_journal(e):
        content = journal_input.value

        if not content or not content.strip():
            return

        on_save(content)

        journal_input.value = ""
        journal_input.update()

        refresh_journal_list()

    # Kolom menulis jurnal
    journal_input = ft.TextField(
        hint_text="Tulis apa saja yang ada di pikiranmu...",
        multiline=True,
        min_lines=5,
        max_lines=5,
        bgcolor="#FFFFFF",
        color="#000000",
        border_radius=12,
    )

    # Daftar jurnal
    journal_list = ft.Column(
        controls=[],
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    journal_menu = ft.Container(
        width=320,
        expand=True,
        bgcolor="#263329",
        border=ft.Border.all(1, "#92BC83"),
        border_radius=ft.BorderRadius.only(
            top_right=30,
            bottom_right=30,
        ),
        padding=12,
        content=ft.Column(
            controls=[
                # Header
                ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text(
                                    "Menu Pet",
                                    size=12,
                                    color="#D6E3D0",
                                ),
                                ft.Text(
                                    "Jurnal",
                                    size=30,
                                    weight=ft.FontWeight.BOLD,
                                    color="#FFFFFF",
                                ),
                            ],
                            spacing=0,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CLOSE,
                            icon_color="#FFFFFF",
                            on_click=on_close,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),

                ft.Divider(color="#92BC83"),

                journal_input,

                ft.Button(
                    content=ft.Text("Simpan"),
                    width=float("inf"),
                    style=ft.ButtonStyle(
                        bgcolor="#6F8468",
                        color="#FFFFFF",
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=save_journal,
                ),

                ft.Divider(color="#92BC83"),

                ft.Text(
                    "Buku Harianmu",
                    size=30,
                    weight=ft.FontWeight.BOLD,
                    color="#FFFFFF",
                ),

                journal_list,
            ],
            spacing=10,
            expand=True,
        ),
    )

    # Isi daftar awal tanpa update sebelum masuk halaman
    refresh_journal_list(update_ui=False)

    return journal_menu