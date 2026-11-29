import random
import time
import flet as ft

DONATE_URL = "https://mir-time.ru"
TG_URL = "https://t.me"

RARITY_COLORS = {
    "COMMON": "#94A3B8",
    "RARE": "#38BDF8",
    "EPIC": "#C084FC",
    "MYTHIC": "#F43F5E",
    "LEGENDARY": "#FBBF24",
}

CASES = {
    "donate": {
        "name": "Донат-Кейс",
        "price": 150,
        "icon": ft.Icons.WORKSPACE_PREMIUM_ROUNDED,
        "color": "#00E5FF",
        "desc": "Привилегии сервера Mir-Time и префиксы",
        "items": [
            {"name": "50 Монет", "rarity": "COMMON", "sell": 50, "weight": 35, "icon": ft.Icons.MONETIZATION_ON_ROUNDED},
            {"name": "Привилегия [VIP]", "rarity": "RARE", "sell": 180, "weight": 28, "icon": ft.Icons.STAR_ROUNDED},
            {"name": "Привилегия [PREMIUM]", "rarity": "EPIC", "sell": 400, "weight": 18, "icon": ft.Icons.DIAMOND_ROUNDED},
            {"name": "Привилегия [LEGEND]", "rarity": "MYTHIC", "sell": 950, "weight": 12, "icon": ft.Icons.LOCAL_FIRE_DEPARTMENT_ROUNDED},
            {"name": "Привилегия [OVERLORD]", "rarity": "LEGENDARY", "sell": 2500, "weight": 7, "icon": ft.Icons.AUTO_AWESOME_ROUNDED},
        ],
    },
    "anarchy": {
        "name": "Кейс Анархиста",
        "price": 250,
        "icon": ft.Icons.BOLT_ROUNDED,
        "color": "#F43F5E",
        "desc": "Трапка Бога, талисманы и PvP-артефакты",
        "items": [
            {"name": "Тотем бессмертия x2", "rarity": "COMMON", "sell": 90, "weight": 35, "icon": ft.Icons.FAVORITE_ROUNDED},
            {"name": "Сфера Скорости II", "rarity": "RARE", "sell": 280, "weight": 27, "icon": ft.Icons.FLASH_ON_ROUNDED},
            {"name": "Талисман Крушителя", "rarity": "EPIC", "sell": 650, "weight": 20, "icon": ft.Icons.SHIELD_ROUNDED},
            {"name": "Элитры + Фейерверки", "rarity": "MYTHIC", "sell": 1400, "weight": 11, "icon": ft.Icons.FLIGHT_TAKEOFF_ROUNDED},
            {"name": "⚡ ТРАПКА БОГА", "rarity": "LEGENDARY", "sell": 3500, "weight": 7, "icon": ft.Icons.WHATSHOT_ROUNDED},
        ],
    },
    "resources": {
        "name": "Кейс Скупщика",
        "price": 100,
        "icon": ft.Icons.INVENTORY_2_ROUNDED,
        "color": "#34D399",
        "desc": "Редкие блоки и ресурсы для базы",
        "items": [
            {"name": "Стак Обсидиана", "rarity": "COMMON", "sell": 40, "weight": 38, "icon": ft.Icons.GRID_VIEW_ROUNDED},
            {"name": "16 Алмазных блоков", "rarity": "RARE", "sell": 130, "weight": 28, "icon": ft.Icons.HEXAGON_ROUNDED},
            {"name": "Шалкер с зельями", "rarity": "EPIC", "sell": 290, "weight": 18, "icon": ft.Icons.ALL_INBOX_ROUNDED},
            {"name": "Маяк + Незерит", "rarity": "MYTHIC", "sell": 700, "weight": 10, "icon": ft.Icons.LIGHT_MODE_ROUNDED},
            {"name": "Стак Незеритовых блоков", "rarity": "LEGENDARY", "sell": 1900, "weight": 6, "icon": ft.Icons.CROWN_ROUNDED if hasattr(ft.Icons, "CROWN_ROUNDED") else ft.Icons.EMOJI_EVENTS_ROUNDED},
        ],
    },
}


def pick_weighted_item(items):
    total = sum(x["weight"] for x in items)
    r = random.uniform(0, total)
    upto = 0
    for item in items:
        if upto + item["weight"] >= r:
            return item
        upto += item["weight"]
    return items.copy().pop(0)


def main(page: ft.Page):
    state = {
        "balance": 1000,
        "opened": 0,
        "current_case": "anarchy",
        "spinning": False,
        "inventory": [],
        "promo_used": False,
    }

    page.title = "Mir-Time • Симулятор Кейсов"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#070B14"
    page.padding = 0

    # --- ЭКРАН ЗАГРУЗКИ ---
    splash_bar = ft.ProgressBar(width=230, height=6, border_radius=5, color="#00E5FF", bgcolor="#1E293B", value=0.1)
    splash_txt = ft.Text("Загрузка кейсов Mir-Time...", size=12, color="#94A3B8")
    splash_view = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Icon(ft.Icons.CASINO_ROUNDED, color="#070B14", size=54),
                    width=104,
                    height=104,
                    border_radius=52,
                    gradient=ft.LinearGradient(colors=["#00E5FF", "#0055FF"]),
                    alignment=ft.alignment.center,
                    shadow=ft.BoxShadow(blur_radius=32, color="#00E5FF88"),
                ),
                ft.Container(height=16),
                ft.Text("MIR-TIME CASES", size=28, weight=ft.FontWeight.BOLD, color="#F8FAFC"),
                ft.Text("ANARCHY CASE SIMULATOR", size=11, weight=ft.FontWeight.W600, color="#00E5FF"),
                ft.Container(height=28),
                splash_bar,
                ft.Container(height=8),
                splash_txt,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        expand=True,
        bgcolor="#070B14",
        alignment=ft.alignment.center,
    )
    # --- ОСНОВНОЙ ИНТЕРФЕЙС СИМУЛЯТОРА ---
    bal_text = ft.Text(f"{state['balance']} ₽", size=16, weight=ft.FontWeight.BOLD, color="#34D399")
    opened_text = ft.Text("Открыто: 0", size=12, color="#94A3B8")

    case_title = ft.Text("", size=18, weight=ft.FontWeight.BOLD, color="#F8FAFC")
    case_desc = ft.Text("", size=12, color="#94A3B8")

    roulette_icon = ft.Icon(ft.Icons.HELP_OUTLINE_ROUNDED, size=48, color="#00E5FF")
    roulette_name = ft.Text("Нажми «ОТКРЫТЬ КЕЙС»", size=16, weight=ft.FontWeight.BOLD, color="#F8FAFC", text_align=ft.TextAlign.CENTER)
    roulette_rarity = ft.Text("ГОТОВ К ПРОКРУТКЕ", size=11, weight=ft.FontWeight.BOLD, color="#00E5FF")

    roulette_box = ft.Container(
        content=ft.Column(
            [roulette_rarity, roulette_icon, roulette_name],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        height=165,
        border_radius=18,
        bgcolor="#0D1526",
        border=ft.border.all(2, "#00E5FF66"),
        shadow=ft.BoxShadow(blur_radius=24, color="#00E5FF33"),
        alignment=ft.alignment.center,
        scale=ft.Scale(1.0),
        animate_scale=ft.Animation(200, ft.AnimationCurve.EASE_OUT),
    )

    open_btn_text = ft.Text("ОТКРЫТЬ КЕЙС", size=14, weight=ft.FontWeight.BOLD, color="#070B14")
    open_btn = ft.Container(
        content=ft.Row(
            [ft.Icon(ft.Icons.CASINO_ROUNDED, color="#070B14", size=20), open_btn_text],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        ),
        height=48,
        border_radius=14,
        gradient=ft.LinearGradient(colors=["#00E5FF", "#0055FF"]),
        alignment=ft.alignment.center,
    )

    inv_list = ft.ListView(expand=True, spacing=6)

    def update_balance_ui():
        bal_text.value = f"{state['balance']} ₽"
        opened_text.value = f"Открыто: {state['opened']}"

    def render_inventory():
        inv_list.controls.clear()
        if not state["inventory"]:
            inv_list.controls.append(
                ft.Text("Инвентарь пуст — открой свой первый кейс!", size=12, color="#64748B", text_align=ft.TextAlign.CENTER)
            )
        else:
            for idx, item in enumerate(reversed(state["inventory"])):
                r_col = RARITY_COLORS.get(item["rarity"], "#94A3B8")
                real_idx = len(state["inventory"]) - 1 - idx

                def sell_one(_, i=real_idx):
                    if 0 <= i < len(state["inventory"]):
                        sold = state["inventory"].pop(i)
                        state["balance"] += sold["sell"]
                        update_balance_ui()
                        render_inventory()
                        page.update()

                row = ft.Container(
                    content=ft.Row(
                        [
                            ft.Row(
                                [
                                    ft.Icon(item["icon"], color=r_col, size=20),
                                    ft.Column(
                                        [
                                            ft.Text(item["name"], size=13, weight=ft.FontWeight.W600, color="#F8FAFC"),
                                            ft.Text(item["rarity"], size=10, weight=ft.FontWeight.BOLD, color=r_col),
                                        ],
                                        spacing=1,
                                    ),
                                ],
                                spacing=10,
                            ),
                            ft.Container(
                                content=ft.Text(f"Продать +{item['sell']} ₽", size=11, weight=ft.FontWeight.BOLD, color="#34D399"),
                                padding=ft.padding.symmetric(horizontal=10, vertical=6),
                                border_radius=9,
                                bgcolor="#34D3991A",
                                border=ft.border.all(1, "#34D39955"),
                                on_click=sell_one,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=10,
                    border_radius=12,
                    bgcolor="#0D1526",
                    border=ft.border.all(1, r_col + "44"),
                )
                inv_list.controls.append(row)

    case_tabs = {}

    def select_case(c_key):
        if state["spinning"]:
            return
        state["current_case"] = c_key
        c = CASES[c_key]
        case_title.value = c["name"]
        case_desc.value = c["desc"]
        open_btn_text.value = f"ОТКРЫТЬ ЗА {c['price']} ₽"
        roulette_icon.name = c["icon"]
        roulette_icon.color = c["color"]
        roulette_name.value = f"Шанс выбить топ-лут из «{c['name']}»"
        roulette_rarity.value = "НАЖМИ КНОПКУ НИЖЕ"
        roulette_rarity.color = c["color"]
        roulette_box.border = ft.border.all(2, c["color"] + "66")

        for k, tab in case_tabs.items():
            active = (k == c_key)
            tab.bgcolor = CASES[k]["color"] if active else "#0D1526"
            tab.content.color = "#070B14" if active else "#94A3B8"
        page.update()

    for k, c_data in CASES.items():
        t = ft.Container(
            content=ft.Text(c_data["name"], size=11, weight=ft.FontWeight.BOLD, color="#94A3B8"),
            padding=ft.padding.symmetric(horizontal=12, vertical=8),
            border_radius=11,
            bgcolor="#0D1526",
            border=ft.border.all(1, c_data["color"] + "55"),
            on_click=lambda _, key=k: select_case(key),
        )
        case_tabs[k] = t

    tabs_row = ft.Row(list(case_tabs.values()), alignment=ft.MainAxisAlignment.CENTER, spacing=6)
    def spin_case(e):
        if state["spinning"]:
            return
        c = CASES[state["current_case"]]
        if state["balance"] < c["price"]:
            roulette_rarity.value = "НЕДОСТАТОЧНО СРЕДСТВ!"
            roulette_rarity.color = "#F87171"
            roulette_name.value = "Продай лут или введи промокод MIRTIME"
            page.update()
            return

        state["spinning"] = True
        state["balance"] -= c["price"]
        update_balance_ui()
        open_btn.opacity = 0.5
        page.update()

        def worker():
            items = c["items"]
            winner = pick_weighted_item(items)
            delays = [0.05] * 8 + [0.09] * 6 + [0.15] * 4 + [0.24] * 2
            for d in delays:
                fake = random.choice(items)
                col = RARITY_COLORS[fake["rarity"]]
                roulette_icon.name = fake["icon"]
                roulette_icon.color = col
                roulette_name.value = fake["name"]
                roulette_rarity.value = fake["rarity"]
                roulette_rarity.color = col
                roulette_box.border = ft.border.all(2, col)
                page.update()
                time.sleep(d)

            win_col = RARITY_COLORS[winner["rarity"]]
            roulette_icon.name = winner["icon"]
            roulette_icon.color = win_col
            roulette_name.value = f"ВЫПАЛО: {winner['name']}"
            roulette_rarity.value = f"★ {winner['rarity']} ★"
            roulette_rarity.color = win_col
            roulette_box.border = ft.border.all(2.5, win_col)
            roulette_box.scale = ft.Scale(1.06)
            page.update()
            time.sleep(0.25)
            roulette_box.scale = ft.Scale(1.0)

            state["opened"] += 1
            state["inventory"].append(winner)
            state["spinning"] = False
            open_btn.opacity = 1.0
            update_balance_ui()
            render_inventory()
            page.update()

        page.run_thread(worker)

    open_btn.on_click = spin_case

    promo_field = ft.TextField(
        hint_text="Промокод (MIRTIME)",
        expand=True,
        height=40,
        text_size=12,
        border_radius=10,
        bgcolor="#0D1526",
        border_color="#00E5FF44",
    )

    def apply_promo(e):
        code = promo_field.value.strip().upper()
        if code == "MIRTIME" and not state["promo_used"]:
            state["promo_used"] = True
            state["balance"] += 1500
            promo_field.value = ""
            promo_field.hint_text = "Промокод активирован (+1500 ₽)"
            update_balance_ui()
            page.update()
        else:
            promo_field.value = ""
            promo_field.hint_text = "Неверный или уже использованный код"
            page.update()

    promo_btn = ft.Container(
        content=ft.Text("ОК", size=12, weight=ft.FontWeight.BOLD, color="#070B14"),
        width=54,
        height=40,
        border_radius=10,
        bgcolor="#00E5FF",
        alignment=ft.alignment.center,
        on_click=apply_promo,
    )

    header = ft.Row(
        [
            ft.Column(
                [
                    ft.Text("⚡ MIR-TIME CASES", size=18, weight=ft.FontWeight.BOLD, color="#00E5FF"),
                    opened_text,
                ],
                spacing=1,
            ),
            ft.Row(
                [
                    ft.Container(
                        content=bal_text,
                        padding=ft.padding.symmetric(horizontal=12, vertical=6),
                        border_radius=12,
                        bgcolor="#0D1526",
                        border=ft.border.all(1, "#34D39955"),
                    ),
                    ft.IconButton(
                        ft.Icons.SHOPPING_CART_ROUNDED,
                        icon_color="#00E5FF",
                        tooltip="Купить реальный кейс на mir-time.ru",
                        on_click=lambda _: page.launch_url(DONATE_URL),
                    ),
                ],
                spacing=4,
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    main_view = ft.Container(
        content=ft.Column(
            [
                header,
                tabs_row,
                ft.Column([case_title, case_desc], spacing=2),
                roulette_box,
                open_btn,
                ft.Row([promo_field, promo_btn], spacing=6),
                ft.Text("ТВОЙ ИНВЕНТАРЬ:", size=11, weight=ft.FontWeight.BOLD, color="#64748B"),
                inv_list,
            ],
            spacing=8,
            expand=True,
        ),
        padding=16,
        bgcolor="#070B14",
        expand=True,
    )

    page.add(splash_view)
    page.update()

    def run_splash():
        for val, msg in [(0.4, "Загрузка шансов и редкостей..."), (0.8, "Подготовка рулетки Mir-Time..."), (1.0, "Готово!")]:
            time.sleep(0.3)
            splash_bar.value = val
            splash_txt.value = msg
            page.update()
        time.sleep(0.25)
        page.clean()
        page.add(main_view)
        render_inventory()
        select_case("anarchy")

    page.run_thread(run_splash)


ft.app(target=main)
