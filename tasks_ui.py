from datetime import date, datetime, time, timedelta

import flet as ft

from tasks import COURSES, DEFAULT_COURSE, DEFAULT_PRIORITY

MONTHS_ID = (
    "Januari", "Februari", "Maret", "April",
    "Mei", "Juni", "Juli", "Agustus",
    "September", "Oktober", "November", "Desember",
)

PRIORITY_OPTIONS = (
    ("high", "Tinggi", "#191C17"),
    ("medium", "Sedang", "#4C5A47"),
    ("low", "Rendah", "#82AC74"),
)

PRIORITY_META = {key: (label, color) for key, label, color in PRIORITY_OPTIONS}
PRIORITY_CYCLE = {"high": "medium", "medium": "low", "low": "high"}

FILTER_OPTIONS = (
    (False, "Belum Selesai"),
    (True, "Selesai"),
    (None, "Semua"),
)


def _extract_picked_date(val):
    if isinstance(val, datetime):
        if val.tzinfo is not None:
            val = val.astimezone()
        return (val + timedelta(hours=12)).date()
    if isinstance(val, date):
        return val
    return None


def format_task_deadline(deadline_str, now=None):
    """Mengubah string ISO deadline menjadi label singkat dan status overdue."""
    if not isinstance(deadline_str, str) or not deadline_str.strip():
        return None, False

    cleaned = deadline_str.strip()
    now = now or datetime.now()
    has_time = len(cleaned) > 10

    try:
        if has_time:
            dt = datetime.fromisoformat(cleaned)
            if dt.tzinfo is not None:
                dt = dt.astimezone().replace(tzinfo=None)
        else:
            dt = datetime.combine(date.fromisoformat(cleaned), time(23, 59))
    except ValueError:
        return None, False

    days_diff = (dt.date() - now.date()).days
    if days_diff == 0:
        label = "Hari ini"
    elif days_diff == 1:
        label = "Besok"
    elif days_diff == -1:
        label = "Kemarin"
    else:
        label = f"{dt.day} {MONTHS_ID[dt.month - 1]}"

    if has_time:
        label = f"{label}, {dt:%H:%M}"

    return label, dt < now


def create_tasks_menu(
    page,
    on_close,
    on_add,
    on_toggle,
    on_delete,
    on_get_tasks,
    on_update_priority=None,
):
    selected_course = None
    selected_priority = DEFAULT_PRIORITY
    current_filter = False
    selected_date = None
    selected_time = None

    def build_deadline_iso():
        if selected_date is None and selected_time is None:
            return None
        if selected_date is not None and selected_time is None:
            return selected_date.isoformat()
        target_date = selected_date or datetime.now().date()
        return datetime.combine(target_date, selected_time).isoformat()

    def update_deadline_labels(update_ui=True):
        if selected_date is not None:
            date_label.value = selected_date.strftime("%d/%m/%Y")
            date_label.color = "#191C17"
        else:
            date_label.value = "DD/MM/YYYY"
            date_label.color = "#6B7568"

        if selected_time is not None:
            time_label.value = selected_time.strftime("%H:%M")
            time_label.color = "#191C17"
        else:
            time_label.value = "HH:MM"
            time_label.color = "#6B7568"

        clear_deadline_btn.visible = (
            selected_date is not None or selected_time is not None
        )
        if update_ui:
            deadline_box.update()

    def on_date_picked(e):
        nonlocal selected_date
        picked = _extract_picked_date(e.control.value)
        if picked is not None:
            selected_date = picked
            update_deadline_labels()

    def on_time_picked(e):
        nonlocal selected_time
        if e.control.value is not None:
            selected_time = e.control.value
            update_deadline_labels()

    def clear_deadline(e=None):
        nonlocal selected_date, selected_time
        selected_date = None
        selected_time = None
        update_deadline_labels()

    today = datetime.now()
    date_picker = ft.DatePicker(
        first_date=datetime(today.year - 1, 1, 1),
        last_date=datetime(today.year + 5, 12, 31),
        current_date=today,
        on_change=on_date_picked,
    )
    time_picker = ft.TimePicker(
        on_change=on_time_picked,
        confirm_text="Pilih",
        cancel_text="Batal",
    )

    def select_priority(priority_key):
        nonlocal selected_priority
        selected_priority = priority_key
        for key, btn in priority_buttons.items():
            is_active = key == selected_priority
            btn.border = ft.Border.all(2 if is_active else 1, "#FFFFFF")
            btn.opacity = 1.0 if is_active else 0.55
        priority_row.update()

    def select_filter(filter_value):
        nonlocal current_filter
        current_filter = filter_value
        for val, tab in filter_tabs.items():
            is_active = val == current_filter
            tab.bgcolor = "#92BC83" if is_active else "transparent"
            tab.content.weight = (
                ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL
            )
        filter_bar.update()
        refresh_task_list()

    def toggle_entry(task_id):
        on_toggle(task_id)
        refresh_task_list()

    def delete_entry(task_id):
        on_delete(task_id)
        refresh_task_list()

    def cycle_priority(task_id, current_priority):
        if on_update_priority is None:
            return
        next_priority = PRIORITY_CYCLE.get(current_priority, DEFAULT_PRIORITY)
        on_update_priority(task_id, next_priority)
        refresh_task_list()

    def refresh_task_list(update_ui=True):
        items = on_get_tasks(completed=current_filter)
        task_list.controls.clear()

        if not items:
            empty_msg = (
                "Belum ada tugas yang selesai."
                if current_filter is True
                else "Belum ada tugas. Yuk, tambah tugas baru!"
            )
            task_list.controls.append(
                ft.Text(empty_msg, color="#D6E3D0", size=13)
            )
        else:
            now = datetime.now()
            for task in items:
                task_id = task["id"]
                is_done = bool(task.get("completed", False))
                course = task.get("course", DEFAULT_COURSE)
                priority = task.get("priority", DEFAULT_PRIORITY)
                prio_label, prio_color = PRIORITY_META.get(
                    priority, PRIORITY_META[DEFAULT_PRIORITY]
                )
                deadline_text, is_overdue = format_task_deadline(
                    task.get("deadline"), now
                )

                meta_controls = [
                    ft.Container(
                        content=ft.Text(
                            course,
                            size=11,
                            weight=ft.FontWeight.BOLD,
                            color="#1E221C",
                        ),
                        bgcolor="#92BC83",
                        border_radius=8,
                        padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                    ),
                    ft.Container(
                        content=ft.Text(
                            prio_label,
                            size=10,
                            color="#FFFFFF",
                        ),
                        bgcolor=prio_color,
                        border_radius=8,
                        padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                        tooltip="Klik untuk ubah prioritas" if on_update_priority else None,
                        on_click=(
                            (lambda e, tid=task_id, p=priority: cycle_priority(tid, p))
                            if on_update_priority
                            else None
                        ),
                    ),
                ]

                if deadline_text:
                    meta_controls.append(
                        ft.Text(
                            deadline_text,
                            size=11,
                            color="#B3261E" if (is_overdue and not is_done) else "#1E221C",
                            weight=(
                                ft.FontWeight.BOLD
                                if (is_overdue and not is_done)
                                else ft.FontWeight.NORMAL
                            ),
                        )
                    )

                task_card = ft.Container(
                    bgcolor="#FFFFFF",
                    border_radius=10,
                    padding=ft.Padding.symmetric(horizontal=8, vertical=8),
                    content=ft.Row(
                        controls=[
                            ft.Checkbox(
                                value=is_done,
                                active_color="#92BC83",
                                check_color="#1E221C",
                                border_side=ft.BorderSide(width=1.5, color="#313E2D"),
                                on_change=lambda e, tid=task_id: toggle_entry(tid),
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        task.get("title", ""),
                                        size=14,
                                        weight=ft.FontWeight.BOLD,
                                        color="#6B7568" if is_done else "#1E221C",
                                        style=(
                                            ft.TextStyle(
                                                decoration=ft.TextDecoration.LINE_THROUGH
                                            )
                                            if is_done
                                            else None
                                        ),
                                    ),
                                    ft.Row(
                                        controls=meta_controls,
                                        spacing=6,
                                        wrap=True,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                ],
                                spacing=4,
                                expand=True,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                icon_color="#263329",
                                icon_size=20,
                                tooltip="Hapus tugas",
                                on_click=lambda e, tid=task_id: delete_entry(tid),
                            ),
                        ],
                        spacing=4,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                )
                task_list.controls.append(task_card)

        if update_ui:
            task_list.update()

    def select_course(course_name):
        nonlocal selected_course
        selected_course = course_name
        if selected_course:
            course_label.value = selected_course
            course_label.color = "#191C17"
        else:
            course_label.value = "Pilih Mata Kuliah"
            course_label.color = "#6B7568"
        course_box.update()

    def submit_task(e=None):
        title = title_input.value
        if not title or not title.strip():
            error_label.value = "Nama tugas wajib diisi"
            error_label.visible = True
            error_label.update()
            return

        if error_label.visible:
            error_label.visible = False
            error_label.update()

        course = selected_course or DEFAULT_COURSE
        deadline_iso = build_deadline_iso()

        on_add(
            title.strip(),
            priority=selected_priority,
            course=course,
            deadline=deadline_iso,
        )

        title_input.value = ""
        title_input.update()
        select_course(None)
        clear_deadline()
        refresh_task_list()

    title_input = ft.TextField(
        hint_text="Contoh: Latihan Bab 4",
        bgcolor="#FFFFFF",
        color="#191C17",
        border_color="#6F8468",
        border_width=2,
        border_radius=10,
        text_size=13,
        content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
        on_submit=submit_task,
    )

    error_label = ft.Text("", size=11, color="#FFB4AB", visible=False)

    course_label = ft.Text("Pilih Mata Kuliah", size=12, color="#6B7568")

    course_box = ft.Container(
        height=44,
        bgcolor="#FFFFFF",
        border=ft.Border.all(2, "#6F8468"),
        border_radius=10,
        padding=ft.Padding.symmetric(horizontal=10, vertical=0),
        content=ft.PopupMenuButton(
            tooltip="Pilih mata kuliah",
            content=ft.Row(
                controls=[
                    course_label,
                    ft.Icon(ft.Icons.ARROW_DROP_DOWN, size=20, color="#191C17"),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            items=[
                ft.PopupMenuItem(
                    content=ft.Text(c, size=13),
                    on_click=lambda e, cname=c: select_course(cname),
                )
                for c in COURSES
            ],
        ),
    )

    date_label = ft.Text("DD/MM/YYYY", size=11, color="#6B7568")
    time_label = ft.Text("HH:MM", size=11, color="#6B7568")
    clear_deadline_btn = ft.Container(
        content=ft.Icon(ft.Icons.CLOSE, size=14, color="#6B7568"),
        visible=False,
        tooltip="Hapus tenggat",
        on_click=clear_deadline,
    )

    def open_date_picker(e=None):
        if page is not None:
            page.show_dialog(date_picker)

    def open_time_picker(e=None):
        if page is not None:
            page.show_dialog(time_picker)

    deadline_box = ft.Container(
        height=44,
        bgcolor="#FFFFFF",
        border=ft.Border.all(2, "#6F8468"),
        border_radius=10,
        padding=ft.Padding.symmetric(horizontal=8, vertical=0),
        content=ft.Row(
            controls=[
                ft.Container(
                    content=ft.Row(
                        controls=[
                            date_label,
                            ft.Icon(ft.Icons.CALENDAR_MONTH, size=16, color="#191C17"),
                        ],
                        spacing=3,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    on_click=open_date_picker,
                ),
                ft.Container(
                    content=ft.Row(
                        controls=[
                            time_label,
                            ft.Icon(ft.Icons.ACCESS_TIME, size=16, color="#191C17"),
                        ],
                        spacing=3,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    on_click=open_time_picker,
                ),
                clear_deadline_btn,
            ],
            spacing=6,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    priority_buttons = {}
    for key, label, color in PRIORITY_OPTIONS:
        is_active = key == selected_priority
        btn = ft.Container(
            expand=True,
            height=34,
            bgcolor=color,
            border=ft.Border.all(2 if is_active else 1, "#FFFFFF"),
            border_radius=10,
            opacity=1.0 if is_active else 0.55,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(label, size=12, color="#FFFFFF", weight=ft.FontWeight.BOLD),
            on_click=lambda e, k=key: select_priority(k),
        )
        priority_buttons[key] = btn

    priority_row = ft.Row(controls=list(priority_buttons.values()), spacing=6)

    filter_tabs = {}
    for val, label in FILTER_OPTIONS:
        is_active = val == current_filter
        tab = ft.Container(
            expand=True,
            bgcolor="#92BC83" if is_active else "transparent",
            border_radius=8,
            padding=ft.Padding.symmetric(vertical=6, horizontal=4),
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                label,
                size=12,
                color="#1E221C",
                weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL,
                text_align=ft.TextAlign.CENTER,
            ),
            on_click=lambda e, v=val: select_filter(v),
        )
        filter_tabs[val] = tab

    filter_bar = ft.Container(
        bgcolor="#FFFFFF",
        border_radius=10,
        padding=4,
        content=ft.Row(controls=list(filter_tabs.values()), spacing=4),
    )

    task_list = ft.Column(
        controls=[],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    tasks_menu = ft.Container(
        width=380,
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
                ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text("Menu Pet", size=12, color="#D6E3D0"),
                                ft.Text(
                                    "Tugas",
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
                ft.Text("Nama Tugas*", size=13, color="#FFFFFF"),
                title_input,
                error_label,
                ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text("Mata Kuliah*", size=13, color="#FFFFFF"),
                                course_box,
                            ],
                            spacing=4,
                            expand=5,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text("Tenggat", size=13, color="#FFFFFF"),
                                deadline_box,
                            ],
                            spacing=4,
                            expand=6,
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
                ft.Text("Prioritas*", size=13, color="#FFFFFF"),
                priority_row,
                ft.Button(
                    content=ft.Text("Tambah", weight=ft.FontWeight.BOLD),
                    width=float("inf"),
                    style=ft.ButtonStyle(
                        bgcolor="#6F8468",
                        color="#FFFFFF",
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=submit_task,
                ),
                ft.Divider(color="#92BC83"),
                filter_bar,
                task_list,
            ],
            spacing=8,
            expand=True,
        ),
    )

    refresh_task_list(update_ui=False)
    return tasks_menu
