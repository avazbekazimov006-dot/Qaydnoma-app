import flet as ft
import json
import os
from datetime import datetime

DATA_FILE = "qaydnoma_db.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_data(notes):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def main(page: ft.Page):
    page.title = "Qaydnoma Pro"
    page.bgcolor = "#121212"
    page.padding = 12
    page.scroll = "auto"

    # Doimiy xotiradan yuklash
    notes = load_data()

    # Ilova holati (State)
    state = {
        "tab": "notes",        # "notes", "archive", "trash"
        "grid": True,          # True = 2 ustunli (Google Keep), False = 1 ustunli
        "dark": True,          # Dark / Light rejim
        "selected_color": "#1E1F22"
    }

    # Ranglar palitrasi (Dark va Light uchun mos)
    colors_dark = ["#1E1F22", "#2C2224", "#28261E", "#1C2922", "#1B2531", "#261E2E"]
    colors_light = ["#FFFFFF", "#FAD2CF", "#FEEFC3", "#CEEAD6", "#D2E3FC", "#E9D2FD"]

    # UI elementlari
    search_field = ft.TextField(
        hint_text="Qaydlarni qidirish...",
        border_radius=25,
        dense=True,
        expand=True,
        on_change=lambda e: render()
    )

    notes_container = ft.Column(spacing=10)
    status_text = ft.Text("", size=12, color="grey")

    # Yangi qayd / Tahrirlash oynasi (Inline panel - Dialog xatolarisiz 100% xavfsiz)
    edit_id = {"value": None}
    title_input = ft.TextField(hint_text="Sarlavha (ixtiyoriy)...", dense=True)
    body_input = ft.TextField(
        hint_text="Qaydnoma matnini yozing...",
        multiline=True,
        min_lines=3,
        max_lines=6
    )
    color_row = ft.Row(spacing=8)

    editor_card = ft.Card(
        visible=False,
        content=ft.Container(
            padding=12,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text("Qaydnoma muharriri", weight="bold", size=15),
                    title_input,
                    body_input,
                    ft.Text("Kartochka rangi:", size=12, color="grey"),
                    color_row,
                    ft.Row(
                        alignment="spaceBetween",
                        controls=[
                            ft.OutlinedButton(
                                content=ft.Text("Bekor qilish"),
                                on_click=lambda e: close_editor()
                            ),
                            ft.ElevatedButton(
                                content=ft.Text("Saqlash"),
                                bgcolor="#1A73E8",
                                color="white",
                                on_click=lambda e: save_note_action()
                            )
                        ]
                    )
                ]
            )
        )
    )

    def select_color(c):
        def _handler(e):
            state["selected_color"] = c
            build_color_picker()
            page.update()
        return _handler

    def build_color_picker():
        color_row.controls.clear()
        palette = colors_dark if state["dark"] else colors_light
        for c in palette:
            is_sel = (state["selected_color"] == c)
            color_row.controls.append(
                ft.Container(
                    width=30,
                    height=30,
                    bgcolor=c,
                    border_radius=15,
                    content=ft.Text("✓" if is_sel else "", size=14, weight="bold"),
                    alignment=ft.alignment.center if hasattr(ft, "alignment") else None,
                    on_click=select_color(c)
                )
            )

    def open_editor(note=None):
        if note:
            edit_id["value"] = note["id"]
            title_input.value = note.get("title", "")
            body_input.value = note.get("text", "")
            state["selected_color"] = note.get("color", colors_dark[0] if state["dark"] else colors_light[0])
        else:
            edit_id["value"] = None
            title_input.value = ""
            body_input.value = ""
            state["selected_color"] = colors_dark[0] if state["dark"] else colors_light[0]
        build_color_picker()
        editor_card.visible = True
        page.update()

    def close_editor():
        editor_card.visible = False
        edit_id["value"] = None
        page.update()

    def save_note_action():
        t = title_input.value.strip() if title_input.value else ""
        b = body_input.value.strip() if body_input.value else ""
        if not t and not b:
            close_editor()
            return

        now_str = datetime.now().strftime("%d.%m %H:%M")

        if edit_id["value"] is not None:
            for n in notes:
                if n["id"] == edit_id["value"]:
                    n["title"] = t
                    n["text"] = b
                    n["color"] = state["selected_color"]
                    n["updated"] = now_str
                    break
        else:
            new_note = {
                "id": int(datetime.now().timestamp() * 1000),
                "title": t,
                "text": b,
                "done": False,
                "status": "notes",  # "notes", "archive", "trash"
                "color": state["selected_color"],
                "updated": now_str
            }
            notes.insert(0, new_note)

        save_data(notes)
        close_editor()
        render()

    # Harakatlar (Checkbox, Arxiv, Chiqitdon, Tiklash, Butunlay o'chirish)
    def toggle_done(note_id):
        def _handler(e):
            for n in notes:
                if n["id"] == note_id:
                    n["done"] = not n.get("done", False)
                    break
            save_data(notes)
            render()
        return _handler

    def change_status(note_id, new_status):
        def _handler(e):
            for n in notes:
                if n["id"] == note_id:
                    n["status"] = new_status
                    break
            save_data(notes)
            render()
        return _handler

    def delete_forever(note_id):
        def _handler(e):
            nonlocal notes
            notes = [n for n in notes if n["id"] != note_id]
            save_data(notes)
            render()
        return _handler

    def edit_click(note_obj):
        def _handler(e):
            open_editor(note_obj)
        return _handler

    def switch_tab(tab_name):
        def _handler(e):
            state["tab"] = tab_name
            render()
        return _handler

    def toggle_grid(e):
        state["grid"] = not state["grid"]
        render()

    def toggle_theme(e):
        state["dark"] = not state["dark"]
        page.bgcolor = "#121212" if state["dark"] else "#F5F7FA"
        render()

    def build_note_card(note):
        text_color = "#E8EAED" if state["dark"] else "#202124"
        sub_color = "#9AA0A6" if state["dark"] else "#5F6368"
        card_bg = note.get("color", "#1E1F22" if state["dark"] else "#FFFFFF")
        if not state["dark"] and card_bg in colors_dark:
            idx = colors_dark.index(card_bg)
            card_bg = colors_light[idx]
        elif state["dark"] and card_bg in colors_light:
            idx = colors_light.index(card_bg)
            card_bg = colors_dark[idx]

        check_mark = "☑" if note.get("done") else "☐"
        title_str = note.get("title", "")
        body_str = note.get("text", "")

        # Tugmalar holatga qarab
        if state["tab"] == "notes":
            actions = ft.Row(
                alignment="spaceBetween",
                controls=[
                    ft.TextButton(content=ft.Text("Tahrir", size=12), on_click=edit_click(note)),
                    ft.TextButton(content=ft.Text("Arxiv", size=12), on_click=change_status(note["id"], "archive")),
                    ft.TextButton(content=ft.Text("O'chirish", size=12, color="#F28B82"), on_click=change_status(note["id"], "trash")),
                ]
            )
        elif state["tab"] == "archive":
            actions = ft.Row(
                alignment="spaceBetween",
                controls=[
                    ft.TextButton(content=ft.Text("Qaytarish", size=12), on_click=change_status(note["id"], "notes")),
                    ft.TextButton(content=ft.Text("O'chirish", size=12, color="#F28B82"), on_click=change_status(note["id"], "trash")),
                ]
            )
        else:  # trash
            actions = ft.Row(
                alignment="spaceBetween",
                controls=[
                    ft.TextButton(content=ft.Text("Tiklash", size=12, color="#81C995"), on_click=change_status(note["id"], "notes")),
                    ft.TextButton(content=ft.Text("Yo'q qilish", size=12, color="#F28B82"), on_click=delete_forever(note["id"])),
                ]
            )

        card_controls = []
        if title_str:
            card_controls.append(
                ft.Row(
                    controls=[
                        ft.TextButton(
                            content=ft.Text(check_mark, size=18, color=text_color),
                            on_click=toggle_done(note["id"])
                        ),
                        ft.Text(title_str, weight="bold", size=15, color=text_color, expand=True)
                    ]
                )
            )
        else:
            card_controls.append(
                ft.Row(
                    controls=[
                        ft.TextButton(
                            content=ft.Text(check_mark, size=18, color=text_color),
                            on_click=toggle_done(note["id"])
                        ),
                        ft.Text(body_str, size=14, color=text_color, expand=True)
                    ]
                )
            )

        if title_str and body_str:
            card_controls.append(ft.Text(body_str, size=13, color=sub_color))

        card_controls.append(ft.Text(note.get("updated", ""), size=10, color=sub_color))
        card_controls.append(actions)

        return ft.Container(
            bgcolor=card_bg,
            border_radius=14,
            padding=10,
            expand=True,
            content=ft.Column(spacing=4, controls=card_controls)
        )

    # Yuqori panel va bo'lim tugmalari
    tab_notes_btn = ft.ElevatedButton(content=ft.Text("Qaydlar"), on_click=switch_tab("notes"))
    tab_archive_btn = ft.OutlinedButton(content=ft.Text("Arxiv"), on_click=switch_tab("archive"))
    tab_trash_btn = ft.OutlinedButton(content=ft.Text("Chiqitdon"), on_click=switch_tab("trash"))

    def render():
        notes_container.controls.clear()
        query = search_field.value.lower().strip() if search_field.value else ""

        filtered = [
            n for n in notes
            if n.get("status", "notes") == state["tab"]
            and (query in n.get("title", "").lower() or query in n.get("text", "").lower())
        ]

        tab_names = {"notes": "Qaydlar", "archive": "Arxiv", "trash": "Chiqitdon"}
        status_text.value = f"{tab_names[state['tab']]}: {len(filtered)} ta | Jami saqlangan: {len(notes)} ta"

        if not filtered:
            notes_container.controls.append(
                ft.Container(
                    padding=30,
                    content=ft.Text("Bu bo'limda hozircha qaydlar yo'q.", color="grey", size=14)
                )
            )
        else:
            if state["grid"]:
                # 2 ustunli Google Keep panjarasi
                for i in range(0, len(filtered), 2):
                    row_items = [build_note_card(filtered[i])]
                    if i + 1 < len(filtered):
                        row_items.append(build_note_card(filtered[i + 1]))
                    else:
                        row_items.append(ft.Container(expand=True))
                    notes_container.controls.append(ft.Row(spacing=10, controls=row_items))
            else:
                # 1 ustunli ro'yxat
                for n in filtered:
                    notes_container.controls.append(build_note_card(n))

        page.update()

    top_bar = ft.Container(
        padding=6,
        border_radius=30,
        bgcolor="#202124" if state["dark"] else "#E8EAED",
        content=ft.Row(
            controls=[
                search_field,
                ft.TextButton(content=ft.Text("⊞", size=18), on_click=toggle_grid),
                ft.TextButton(content=ft.Text("◐", size=18), on_click=toggle_theme),
            ]
        )
    )

    nav_bar = ft.Row(
        alignment="spaceBetween",
        controls=[
            ft.Row(spacing=6, controls=[tab_notes_btn, tab_archive_btn, tab_trash_btn]),
            ft.ElevatedButton(
                content=ft.Text("+ Yangi", weight="bold"),
                bgcolor="#1A73E8",
                color="white",
                on_click=lambda e: open_editor()
            )
        ]
    )

    page.add(
        top_bar,
        nav_bar,
        status_text,
        editor_card,
        ft.Divider(height=1),
        notes_container
    )

    render()

if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
