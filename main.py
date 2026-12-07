import flet as ft
from datetime import datetime

from storage import load_data
from dashboard_ui import create_dashboard
from deadline_reminder import get_deadline_reminders, get_deadline_message

def main(page: ft.Page):
    page.title = "PetChill"
    page.padding = 0

    page.fonts = {
        "CalSans": "fonts/CalSansVF.ttf",
        "BebasNeue": "fonts/BebasNeue-Regular.ttf",
    }

    page.theme = ft.Theme(
        font_family="CalSans",
    )

    now = datetime.now()

    data = load_data()

    reminder = get_deadline_reminders(data, now)
    deadline_message = get_deadline_message(reminder)

    dashboard, reminder_text, controller = create_dashboard(
        page,
        deadline_message,
        data,
    )

    page.add(dashboard)
    controller.start()

    def refresh_reminder():
        now = datetime.now()

        reminder = get_deadline_reminders(data, now)
        new_message = get_deadline_message(reminder)

        reminder_text.value = new_message
        reminder_text.update()

if __name__ == "__main__":
    ft.run(main, assets_dir="assets")