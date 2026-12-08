import flet as ft
from datetime import datetime

from focus_ui import FocusCard, PetFocusController
from pet_ui import PetView, STATE_MESSAGES
from journal_ui import create_journal_menu
from journal import add_journal, get_journal, delete_journal
from tasks_ui import create_tasks_menu
from tasks import (
    add_task,
    toggle_task,
    delete_task,
    get_tasks,
    find_task,
    update_task_priority,
)
from mood_ui import create_mood_menu
from mood import set_mood, get_mood, get_greeting
from deadline_reminder import get_deadline_reminders, get_deadline_message
from storage import save_data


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


def create_dashboard(
    page=None,
    deadline_message=None,
    data=None,
    pet_view=None,
    focus_card=None,
    extra_controls=None,
):
    if page is None:
        pet_view = pet_view or PetView()
        focus_card = focus_card or FocusCard()
        controls = [pet_view.control, focus_card.control]
        if extra_controls:
            controls.extend(extra_controls)
        return ft.Container(
            expand=True,
            width=float("inf"),
            bgcolor=BG_COLOR,
            padding=0,
            content=ft.Stack(
                expand=True,
                controls=[
                    create_background_pattern(),
                    ft.Container(
                        expand=True,
                        alignment=ft.Alignment.CENTER,
                        padding=20,
                        content=ft.Column(
                            controls=controls,
                            spacing=22,
                            tight=True,
                            alignment=ft.MainAxisAlignment.CENTER,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                    ),
                ],
            ),
        )

    # ===== PET DAN FOCUS TRACKER =====
    pet_view = pet_view or PetView()
    focus_card = focus_card or FocusCard()

    ui_state = {
        "is_journaling": False,
        "task_completed_at": None,
    }

    # ===== DEADLINE REMINDER =====
    reminder_text = ft.Text(
        deadline_message,
        color="#000000",
        text_align=ft.TextAlign.CENTER,
        weight=ft.FontWeight.BOLD,
    )

    # ===== JURNAL =====
    def save_journal(content):
        if not content or not content.strip():
            return

        add_journal(data, content, datetime.now())
        save_data(data)

    def get_journal_list():
        return get_journal(data)

    def delete_journal_entry(journal_id):
        delete_journal(data, journal_id)
        save_data(data)

    journal_visible = False

    def open_journal(e=None):
        nonlocal journal_visible, tasks_visible

        journal_visible = not journal_visible
        if journal_visible:
            tasks_visible = False
            tasks_menu.visible = False
            tasks_panel.visible = False

        journal_menu.visible = journal_visible
        journal_panel.visible = journal_visible
        ui_state["is_journaling"] = journal_visible

        controller.refresh()

    def close_journal(e=None):
        nonlocal journal_visible

        journal_visible = False
        journal_menu.visible = False
        journal_panel.visible = False
        ui_state["is_journaling"] = False

        controller.refresh()

    journal_menu = create_journal_menu(
        close_journal,
        save_journal,
        get_journal_list,
        delete_journal_entry,
    )

    journal_menu.visible = False

    # Container pembungkus jurnal.
    # Ikut disembunyikan agar tidak menghalangi tombol dashboard.
    journal_panel = ft.Container(
        content=journal_menu,
        left=0,
        top=0,
        bottom=0,
        width=320,
        visible=False,
    )

    # ===== TUGAS =====
    def refresh_deadline_message():
        rem = get_deadline_reminders(data, datetime.now())
        new_message = get_deadline_message(rem)
        reminder_text.value = new_message
        controller.idle_message = new_message or STATE_MESSAGES["idle"]

    def handle_add_task(title, priority, course, deadline):
        add_task(
            data,
            title,
            priority=priority,
            now=datetime.now(),
            course=course,
            deadline=deadline,
        )
        save_data(data)
        refresh_deadline_message()
        controller.refresh()

    def handle_toggle_task(task_id):
        existing = find_task(data, task_id)
        was_done = bool(existing.get("completed", False)) if existing else False
        toggle_task(data, task_id, datetime.now())
        save_data(data)
        if not was_done:
            ui_state["task_completed_at"] = datetime.now()
        refresh_deadline_message()
        controller.refresh()

    def handle_delete_task(task_id):
        delete_task(data, task_id)
        save_data(data)
        refresh_deadline_message()
        controller.refresh()

    def handle_update_task_priority(task_id, priority):
        update_task_priority(data, task_id, priority)
        save_data(data)

    def handle_get_tasks(completed=None):
        return get_tasks(data, completed=completed)

    tasks_visible = False

    def open_tasks(e=None):
        nonlocal tasks_visible, journal_visible

        tasks_visible = not tasks_visible
        if tasks_visible:
            journal_visible = False
            journal_menu.visible = False
            journal_panel.visible = False
            ui_state["is_journaling"] = False

        tasks_menu.visible = tasks_visible
        tasks_panel.visible = tasks_visible

        controller.refresh()

    def close_tasks(e=None):
        nonlocal tasks_visible

        tasks_visible = False
        tasks_menu.visible = False
        tasks_panel.visible = False

        controller.refresh()

    tasks_menu = create_tasks_menu(
        page,
        close_tasks,
        handle_add_task,
        handle_toggle_task,
        handle_delete_task,
        handle_get_tasks,
        handle_update_task_priority,
    )
    tasks_menu.visible = False

    tasks_panel = ft.Container(
        content=tasks_menu,
        left=0,
        top=0,
        bottom=0,
        width=380,
        visible=False,
    )

    # ===== MOOD =====
    def handle_select_mood(mood_value):
        set_mood(data, mood_value, datetime.now())
        save_data(data)

    def handle_get_mood():
        return get_mood(data)

    def handle_get_greeting():
        return get_greeting(data)

    mood_visible = False

    def open_mood(e=None):
        nonlocal mood_visible

        mood_visible = not mood_visible
        mood_menu.visible = mood_visible
        mood_panel.visible = mood_visible

        controller.refresh()

    def close_mood(e=None):
        nonlocal mood_visible

        mood_visible = False
        mood_menu.visible = False
        mood_panel.visible = False

        controller.refresh()

    mood_menu = create_mood_menu(
        close_mood,
        handle_select_mood,
        handle_get_mood,
        handle_get_greeting,
    )
    mood_menu.visible = False

    mood_panel = ft.Container(
        content=mood_menu,
        right=0,
        top=0,
        bottom=0,
        width=320,
        visible=False,
    )

    # ===== MENU PET =====
    menu_visible = False

    def toggle_menu(e=None):
        nonlocal menu_visible

        menu_visible = not menu_visible

        task_button.visible = menu_visible
        journal_button.visible = menu_visible
        mood_button.visible = menu_visible

        pet_stack.update()

    task_button = ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(
                    ft.Icons.CHECKLIST,
                    size=35,
                    color="#FFFFFF",
                ),
                ft.Text(
                    "Tugas",
                    color="#FFFFFF",
                    weight=ft.FontWeight.BOLD,
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=5,
        ),
        width=85,
        height=85,
        bgcolor="#263328",
        border_radius=50,
        shadow=ft.BoxShadow(
            blur_radius=8,
            spread_radius=2,
            color="#80000000",
        ),
        alignment=ft.Alignment.CENTER,
        left=12,
        top=100,
        visible=False,
        on_click=open_tasks,
    )

    journal_button = ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(
                    ft.Icons.EDIT_NOTE,
                    size=35,
                    color="#FFFFFF",
                ),
                ft.Text(
                    "Jurnal",
                    color="#FFFFFF",
                    weight=ft.FontWeight.BOLD,
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=5,
        ),
        width=85,
        height=85,
        bgcolor="#263328",
        border_radius=50,
        shadow=ft.BoxShadow(
            blur_radius=8,
            spread_radius=2,
            color="#80000000",
        ),
        alignment=ft.Alignment.CENTER,
        left=12,
        top=245,
        visible=False,
        on_click=open_journal,
    )

    mood_button = ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(
                    ft.Icons.MOOD,
                    size=35,
                    color="#FFFFFF",
                ),
                ft.Text(
                    "Mood",
                    color="#FFFFFF",
                    weight=ft.FontWeight.BOLD,
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=5,
        ),
        width=85,
        height=85,
        bgcolor="#263328",
        border_radius=50,
        shadow=ft.BoxShadow(
            blur_radius=8,
            spread_radius=2,
            color="#80000000",
        ),
        alignment=ft.Alignment.CENTER,
        right=12,
        top=172,
        visible=False,
        on_click=open_mood,
    )

    # ===== PET STACK =====
    pet_stack = ft.Stack(
        width=520,
        height=396,
        alignment=ft.Alignment.CENTER,
        controls=[
            ft.Container(
                content=pet_view.control,
                width=500,
                height=396,
                alignment=ft.Alignment.TOP_CENTER,
                on_click=toggle_menu,
            ),
            task_button,
            journal_button,
            mood_button,
        ],
    )

    # ===== REST REMINDER BANNER =====
    def confirm_break(e=None):
        controller.confirm_break(e)
        save_data(data)

    def close_rest_banner(e=None):
        # Banner disembunyikan sementara.
        # Akumulasi fokus tidak direset.
        rest_banner.visible = False
        rest_banner.update()

    
    rest_banner = ft.Container(
        visible=False,
        width=480,
        bgcolor="#4D5A48",
        border=ft.Border.all(5, "#94BD83"),
        border_radius=16,
        padding=12,
        shadow=ft.BoxShadow(
            blur_radius=15,
            spread_radius=2,
            color="#66000000",
            offset=ft.Offset(0, 5),
        ),
        content=ft.Column(
            controls=[
                # Header
                ft.Row(
                    controls=[
                        ft.Text(
                            "Rest Reminder",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color="#FFFFFF",
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CLOSE,
                            icon_color="#FFFFFF",
                            icon_size=24,
                            on_click=close_rest_banner,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),

                ft.Divider(
                    height=1,
                    thickness=1,
                    color="#94BD83",
                ),

                # Judul utama
                ft.Container(
                    content=ft.Text(
                        "Waktunya istirahat!",
                        size=34,
                        weight=ft.FontWeight.BOLD,
                        color="#FFFFFF",
                    ),
                    margin=ft.Margin.only(top=-7, bottom=-10),
                ),

                # Timer istirahat
                ft.Container(
                    content=ft.Text(
                        "05:00",
                        size=50,
                        font_family="BebasNeue",
                        color="#FFFFFF",
                    ),
                    margin=ft.Margin.only(top=-7, bottom=-10),
                ),

                ft.Container(
                    content=ft.Text(
                        "Jangan lupa istirahat, energi perlu diisi ulang!",
                        size=13,
                        color="#FFFFFF",
                    ),
                margin=ft.Margin.only(top=-7, bottom=-10),
                ),

                # Saran aktivitas
                ft.Container(
                    width=float("inf"),
                    bgcolor="#263329",
                    border_radius=12,
                    padding=10,
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                "Saran aktivitas:",
                                size=13,
                                weight=ft.FontWeight.BOLD,
                                color="#FFFFFF",
                            ),
                            ft.Text(
                                "• Minum air putih\n"
                                "• Istirahatkan mata\n"
                                "• Lakukan peregangan\n"
                                "• Ambil jeda singkat",
                                size=12,
                                color="#FFFFFF",
                            ),
                        ],
                        spacing=3,
                    ),
                    margin=ft.Margin.only(top=10, bottom=-10),
                ),

                # Tombol konfirmasi
                ft.Row(
                    controls=[
                        ft.Button(
                            content=ft.Text(
                                "Sudah istirahat!",
                                size=13,
                                weight=ft.FontWeight.BOLD,
                            ),
                            on_click=confirm_break,
                            style=ft.ButtonStyle(
                                bgcolor="#94BD83",
                                color="#263329",
                                shape=ft.RoundedRectangleBorder(radius=20),
                                padding=ft.Padding.symmetric(
                                    horizontal=22,
                                    vertical=10,
                                ),
                            ),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    margin=ft.Margin.only(top=15, bottom=0),
                ),
            ],
            spacing=5,
            tight=True,
        ),
    )

    # ===== CONTROLLER FOCUS DAN PET =====
    def on_rest_changed(is_rest):
        rest_banner.visible = is_rest

    controller = PetFocusController(
        page,
        data,
        ui_state,
        pet_view,
        focus_card,
        on_rest_changed=on_rest_changed,
    )
    # Pesan deadline ditampilkan di bubble panda saat state IDLE.
    controller.idle_message = deadline_message or STATE_MESSAGES["idle"]

    # ===== HANDLER FOCUS =====
    def start_focus(e=None):
        controller.on_start(e)
        save_data(data)

    def end_focus(e=None):
        controller.on_end(e)
        save_data(data)

    focus_card.start_button.on_click = start_focus
    focus_card.end_button.on_click = end_focus

    # ===== KONTEN DASHBOARD =====
    content = ft.Column(
        controls=[
            # PetView sudah berisi bubble, gambar, glow,
            # platform, dan teks petunjuk.
            pet_stack,
            focus_card.control,
        ],
        spacing=22,
        tight=True,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
    )

    # ===== DASHBOARD STACK =====
    dashboard_stack = ft.Stack(
        expand=True,
        controls=[
            create_background_pattern(),

            ft.Container(
                content=content,
                expand=True,
                alignment=ft.Alignment.CENTER,
                padding=20,
            ),

            # Panel jurnal, tugas, dan mood berada di atas dashboard,
            # tetapi tidak aktif saat disembunyikan.
            journal_panel,
            tasks_panel,
            mood_panel,

            ft.Container(
                content=rest_banner,
                alignment=ft.Alignment.TOP_CENTER,
                top=20,
                left=0,
                right=0,
            ),
        ],
    )


    dashboard = ft.Container(
        content=dashboard_stack,
        expand=True,
        width=float("inf"),
        bgcolor=BG_COLOR,
        padding=0,
    )

    return dashboard, reminder_text, controller