import flet as ft
from dashboard_ui import create_dashboard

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

    page.add(create_dashboard())

if __name__ == "__main__":
    ft.run(main, assets_dir="assets")