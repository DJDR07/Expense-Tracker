import flet as ft
import json
import os
from datetime import datetime

DATA_FILE = "data.json"


# ---------------- DATA ----------------

def load_data():
    if not os.path.exists(DATA_FILE):
        data = {"users": {}}
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)
        return data

    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)

        # If file exists but doesn't contain "users"
        if "users" not in data:
            data["users"] = {}
            with open(DATA_FILE, "w") as f:
                json.dump(data, f, indent=4)

        return data

    except:
        # If file is corrupted
        data = {"users": {}}
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)
        return data


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


data = load_data()


# ---------------- APP ----------------

def main(page: ft.Page):
    page.title = "Smart Expense Tracker"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 400
    page.window_height = 800
    page.padding = 10
    page.scroll = "auto"
    page.theme = ft.Theme(
        color_scheme_seed="blue",
    )

    current_user = {"name": None}

    # ---------- THEME ----------
    def toggle_theme(e):
        page.theme_mode = (
            ft.ThemeMode.DARK
            if page.theme_mode == ft.ThemeMode.LIGHT
            else ft.ThemeMode.LIGHT
        )
        page.update()

    # ---------- SUMMARY CARD ----------
    def summary_card(title, value, color):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(title,
                            weight="bold",
                            ),
                    ft.Text(value,
                            size=26,
                            weight="bold",
                            color=color),
                ],
                spacing=5,
            ),
            padding=20,
            border_radius=16,
            bgcolor=ft.colors.SURFACE_VARIANT,
            expand=True,
        )

    # ---------- LOGIN ----------
    def login_view():
        username = ft.TextField(label="Username", width=300)
        password = ft.TextField(label="Password",
                                password=True,
                                width=300)

        def login(e):
            if username.value in data["users"] and \
               data["users"][username.value]["password"] == password.value:
                current_user["name"] = username.value
                page.go("/dashboard")
            else:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Invalid credentials"))
                page.snack_bar.open = True
                page.update()

        return ft.View(
            "/",
            [
                ft.Container(
                    expand=True,
                    alignment=ft.alignment.center,
                    content=ft.Container(
                        width=350,
                        padding=30,
                        border_radius=20,
                        bgcolor=ft.colors.SURFACE,
                        shadow=ft.BoxShadow(
                            blur_radius=15,
                            color=ft.colors.BLACK26,
                            offset=ft.Offset(0, 5)
                        ),
                        content=ft.Column(
                            [
                                ft.Text("Expense Tracker",
                                        size=26,
                                        weight="bold"),

                                ft.Text("Login to continue",
                                        size=14,
                                        ),

                                username,
                                password,

                                ft.ElevatedButton(
                                    "Login",
                                    width=250,
                                    on_click=login
                                ),

                                ft.TextButton(
                                    "Register",
                                    on_click=lambda e: page.go("/register")
                                )
                            ],
                            spacing=20,
                            horizontal_alignment="center"
                        )
                    )
                )
            ],
        )

    # ---------- REGISTER ----------
    def register_view():
        username = ft.TextField(label="Username")
        password = ft.TextField(label="Password", password=True)

        def register(e):
            if username.value in data["users"]:
                page.snack_bar = ft.SnackBar(ft.Text("User exists"))
                page.snack_bar.open = True
            else:
                data["users"][username.value] = {
                    "password": password.value,
                    "budget": 0,
                    "expenses": []
                }
                save_data(data)
                page.go("/")
            page.update()

        return ft.View(
            "/",
            [
                ft.Container(
                    expand=True,
                    alignment=ft.alignment.center,
                    content=ft.Container(
                        width=350,
                        padding=30,
                        border_radius=20,
                        bgcolor=ft.colors.SURFACE,
                        shadow=ft.BoxShadow(
                            blur_radius=15,
                            color=ft.colors.BLACK26,
                            offset=ft.Offset(0, 5)
                        ),
                        content=ft.Column(
                            [
                                ft.Text("Expense Tracker",
                                        size=26,
                                        weight="bold"),

                                ft.Text("Create a new account",
                                        size=14,
                                        ),    

                                username,
                                password,

                                ft.ElevatedButton(
                                    "Register",
                                    width=250,
                                    on_click=register
                                ),

                                ft.TextButton(
                                    "Back to Login",
                                    on_click=lambda e: page.go("/")
                                )
                            ],
                            spacing=20,
                            horizontal_alignment="center"
                        )
                    )
                )
            ],
        )

    # ---------- CHANGE PASSWORD ----------
    def change_password_view():
        old = ft.TextField(label="Old Password", password=True)
        new = ft.TextField(label="New Password", password=True)

        def change(e):
            user = data["users"][current_user["name"]]
            if user["password"] == old.value:
                user["password"] = new.value
                save_data(data)
                page.snack_bar = ft.SnackBar(
                    ft.Text("Password changed successfully"))
            else:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Wrong old password"))
            page.snack_bar.open = True
            page.update()

        return ft.View(
            "/change_password",
            [
                
                ft.Container(
                    width=350,
                    padding=20,
                    border_radius=20,
                    bgcolor=ft.colors.SURFACE,
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        [
                            ft.Text("Change Password",
                                    size=28,
                                    weight="bold"),
                            old,
                            new,
                            ft.ElevatedButton("Change", on_click=change),
                            ft.TextButton("Back",
                                            on_click=lambda e:
                                            page.go("/dashboard")),
                        ],
                        spacing=20,
                        horizontal_alignment="center"
                    )
                )
            ]
        )
        
    

    # ---------- DASHBOARD ----------
    def dashboard_view():
        user = data["users"][current_user["name"]]
        budget = user["budget"]

        today = datetime.now()
        current_month = today.month
        current_year = today.year
        current_month_name = datetime.now().strftime("%B")

        total = 0

        for exp in user["expenses"]:
            exp_date = datetime.strptime(exp["date"], "%Y-%m-%d")

            if exp_date.month == current_month and exp_date.year == current_year:
                total += exp["amount"]

        remaining = budget - total

        warning = None
        if remaining < 0:
            warning = ft.Container(
                content=ft.Text("⚠ Budget Exceeded!",
                                color=ft.colors.WHITE),
                bgcolor=ft.colors.RED,
                padding=10,
                border_radius=10,
            )
        

        def styled_button(text, route, icon):
            return ft.Container(
                width=260,
                height=55,
                border_radius=15,
                bgcolor=ft.colors.BLUE_500,
                alignment=ft.alignment.center,
                content=ft.Row(
                    [
                        ft.Icon(icon, color="white"),
                        ft.Text(text, color="white", size=16, weight="bold")
                    ],
                    alignment="center",
                    spacing=10
                ),
                on_click=lambda e: page.go(route)
            )

        return ft.View(
            "/dashboard",
            [
                ft.Container(
                    expand=True,
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        [
                            ft.Text(
                                "Expense Tracker Dashboard",
                                size=26,
                                weight="bold"
                            ),
                            
                            ft.IconButton(
                                icon=ft.icons.DARK_MODE
                                if page.theme_mode == ft.ThemeMode.LIGHT
                                else ft.icons.LIGHT_MODE,
                                tooltip="Toggle Theme",
                                on_click=toggle_theme
                            ),
                            
                            ft.Text(
                                f"{current_month_name} {current_year}",
                                size=22,
                                weight="bold"
                            ),

                            ft.Container(
                                padding=20,
                                border_radius=20,
                                bgcolor=ft.colors.BLUE_100,
                                content=ft.Column(
                                    [
                                        ft.Text(
                                            f"Budget: ₹{budget}",
                                            size=16,
                                            weight="bold"
                                        ),

                                        ft.Text(
                                            f"This Month Spent: ₹{total}",
                                            size=16
                                        ),

                                        ft.Text(
                                            f"Remaining: ₹{remaining}",
                                            size=16,
                                            color=ft.colors.GREEN
                                            if remaining >= 0
                                            else ft.colors.RED
                                        ),
                                    ],
                                    spacing=10
                                )
                            ),

                            warning if warning else ft.Container(),

                            ft.Divider(),

                            styled_button("Set Budget", "/budget", ft.icons.ACCOUNT_BALANCE_WALLET),
                            styled_button("Add Expense", "/expense", ft.icons.ADD),
                            styled_button("Expense Summary", "/summary", ft.icons.SUMMARIZE),
                            styled_button("View Expenses", "/period", ft.icons.VIEW_LIST),
                            styled_button("Change Password", "/change_password", ft.icons.LOCK),
                            styled_button("Logout", "/", ft.icons.LOGOUT),
                        ],
                        spacing=15,
                        horizontal_alignment="center",
                        alignment="center"
                    )
                )
            ]
        )
        

    # ---------- BUDGET ----------
    def budget_view():
        budget_field = ft.TextField(label="Monthly Budget")

        def save_budget_click(e):
            data["users"][current_user["name"]]["budget"] = \
                int(budget_field.value)
            save_data(data)
            page.go("/dashboard")

        return ft.View(
            "/budget",
            [
                ft.Container(
                    width=350,
                    padding=20,
                    border_radius=20,
                    bgcolor=ft.colors.SURFACE,
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        [
                            ft.Text("Set Monthly Budget",
                                    size=28,
                                    weight="bold"),
                            budget_field,
                            ft.ElevatedButton("Save", on_click=save_budget_click),
                            ft.TextButton("Back",
                                            on_click=lambda e:
                                            page.go("/dashboard")),
                        ],
                        spacing=20,
                        horizontal_alignment="center"
                    )
                )
            ],
        )
        

    # ---------- EXPENSE ----------
    def expense_view():
        category = ft.TextField(label="Expense Category")
        amount = ft.TextField(label="Amount")
        title = ft.TextField(label="Expense Name")
        date_picker = ft.DatePicker()
        page.overlay.append(date_picker)

        def add(e):
            data["users"][current_user["name"]]["expenses"].append({
                "category": category.value,
                "amount": int(amount.value),
                "title": title.value,
                "date": str(date_picker.value.date())
            })
            save_data(data)
            page.go("/dashboard")

        return ft.View(
            "/expense",
            [
                ft.Container(
                width=350,
                padding=20,
                border_radius=20,
                bgcolor=ft.colors.SURFACE,
                alignment=ft.alignment.center,
                content=ft.Column(
                    [
                        ft.Text("Add Expense", size=28, weight="bold"),
                        title,
                        amount,
                        category,
                        ft.ElevatedButton("Pick Date",
                                        on_click=lambda e:
                                            date_picker.pick_date()),
                        ft.ElevatedButton("Save Expense", on_click=add),
                        ft.TextButton("Back",
                                        on_click=lambda e:
                                        page.go("/dashboard")),
                    ],
                    spacing=20,
                    horizontal_alignment="center",
                    alignment=ft.alignment.center
                    )
                )
            ]
        )
        
    
    # ---------------- UNIFIED SUMMARY (Yearly / Monthly / Weekly) ----------------
    def unified_summary_view():

        user_expenses = data["users"][current_user["name"]]["expenses"]

        selected_mode = ft.Dropdown(
            label="Select Summary Type",
            options=[
                ft.dropdown.Option("Year"),
                ft.dropdown.Option("Month"),
                ft.dropdown.Option("Week"),
            ],
            width=200
        )

        content_column = ft.Column()

        # ---------------- LEVEL 1 ----------------
        def load_level_1(e=None):
            content_column.controls.clear()

            mode = selected_mode.value
            grouped = {}

            for exp in user_expenses:
                date_obj = datetime.strptime(exp["date"], "%Y-%m-%d")

                if mode == "Year":
                    key = date_obj.year

                elif mode == "Month":
                    key = f"{date_obj.year}-{date_obj.month}"

                elif mode == "Week":
                    key = f"{date_obj.year}-W{date_obj.isocalendar()[1]}"

                grouped.setdefault(key, 0)
                grouped[key] += exp["amount"]

            for period, total in grouped.items():
                content_column.controls.append(
                    ft.ElevatedButton(
                        text=f"{period}  →  ₹{total}",
                        on_click=lambda e, p=period: load_level_2(mode, p)
                    )
                )

            content_column.update()

        # ---------------- LEVEL 2 ----------------
        def load_level_2(mode, selected_period):
            content_column.controls.clear()
            category_totals = {}

            for exp in user_expenses:
                date_obj = datetime.strptime(exp["date"], "%Y-%m-%d")

                if mode == "Year":
                    key = date_obj.year
                elif mode == "Month":
                    key = f"{date_obj.year}-{date_obj.month}"
                elif mode == "Week":
                    key = f"{date_obj.year}-W{date_obj.isocalendar()[1]}"

                if str(key) == str(selected_period):
                    category_totals.setdefault(exp["category"], 0)
                    category_totals[exp["category"]] += exp["amount"]
                    
                

            content_column.controls.append(
                ft.Text(f"{selected_period} Category Breakdown", size=20)
            )

            for cat, total in category_totals.items():
                content_column.controls.append(
                    ft.ElevatedButton(
                        text=f"{cat}  →  ₹{total}",
                        on_click=lambda e, c=cat: load_level_3(mode, selected_period, c)
                    )
                )
                
            # --------- PIE CHART START ---------
            sections = []

            for cat, total in category_totals.items():
                sections.append(
                    ft.PieChartSection(
                        value=total,
                        title=cat,
                        radius=80,
                    )
                )

            if sections:   # only show if data exists
                pie_chart = ft.PieChart(
                    sections=sections,
                    sections_space=2,
                    center_space_radius=40,
                    height=250,
                )

                content_column.controls.append(ft.Divider())
                content_column.controls.append(
                    ft.Text("Category Distribution", size=18, weight="bold")
                )
                content_column.controls.append(pie_chart)           

            content_column.update()

        # ---------------- LEVEL 3 ----------------
        def load_level_3(mode, selected_period, selected_category):
            content_column.controls.clear()

            content_column.controls.append(
                ft.Text(f"{selected_category} Expenses", size=20)
            )

            for exp in user_expenses:
                date_obj = datetime.strptime(exp["date"], "%Y-%m-%d")

                if mode == "Year":
                    key = date_obj.year
                elif mode == "Month":
                    key = f"{date_obj.year}-{date_obj.month}"
                elif mode == "Week":
                    key = f"{date_obj.year}-W{date_obj.isocalendar()[1]}"

                if str(key) == str(selected_period) and exp["category"] == selected_category:
                    content_column.controls.append(
                        ft.Card(
                            content=ft.Container(
                                content=ft.Column([
                                    ft.Text(f"Title: {exp['title']}"),
                                    ft.Text(f"Date: {exp['date']}"),
                                    ft.Text(f"Amount: ₹{exp['amount']}")
                                ]),
                                padding=10
                            )
                        )
                    )

            content_column.update()

        selected_mode.on_change = load_level_1

        return ft.View(
            "/summary",
            horizontal_alignment="center",
            controls=[
                ft.Container(
                    width=400,
                    padding=20,
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text("Expense Summary", size=28, weight="bold"),
                                    ft.Container(expand=True),
                                    ft.IconButton(
                                        ft.icons.ARROW_BACK,
                                        on_click=lambda e: (
                                            page.go(page.views[-2].route)
                                            if len(page.views) > 1
                                            else page.go("/dashboard")
                                        )
                                    )
                                ],
                                alignment="spaceBetween"
                            ),
                            selected_mode,
                            content_column 
                        ],
                        spacing=20,
                        horizontal_alignment="center",
                        alignment="center"
                    )
                )
            ]
        )
        

    # ---------- PERIOD VIEW (Weekly / Monthly / Yearly) ----------
    def period_view():
        search = ft.TextField(label="Search Expense Name", width=300)
        
        period_filter = ft.Dropdown(
            label="View By",
            options=[
                ft.dropdown.Option("Daily"),
                ft.dropdown.Option("Weekly"),
                ft.dropdown.Option("Monthly"),
                ft.dropdown.Option("Yearly"),
            ],
            value="Monthly",
            width=200
        )

        expense_list = ft.Column(spacing=10)
        total_text = ft.Text("Total: ₹ 0", size=20, weight="bold", color=ft.colors.BLUE)

        # ---------------- REFRESH EXPENSES ----------------
        def refresh():
            expense_list.controls.clear()
            total_amount = 0
            today = datetime.now()
            current_week = today.isocalendar()[1]
            current_month = today.month
            current_year = today.year

            for i, exp in enumerate(data["users"][current_user["name"]]["expenses"]):
                exp_date = datetime.strptime(exp["date"], "%Y-%m-%d")
                include = False

                # Period filter
                if period_filter.value == "Daily":
                    include = exp_date.date() == today.date()
                elif period_filter.value == "Weekly":
                    include = exp_date.isocalendar()[1] == current_week and exp_date.year == current_year
                elif period_filter.value == "Monthly":
                    include = exp_date.month == current_month and exp_date.year == current_year
                elif period_filter.value == "Yearly":
                    include = exp_date.year == current_year

                # Search filter
                if search.value and search.value.lower() not in exp["title"].lower():
                    include = False
                    
                

                if include:
                    total_amount += exp["amount"]
                    color_map = {
                        "Food": ft.colors.RED_200,
                        "Transport": ft.colors.BLUE_200,
                        "Shopping": ft.colors.GREEN_200,
                        "Entertainment": ft.colors.ORANGE_200,
                        "Other": ft.colors.GREY_300
                    }

                    card_color = color_map.get(exp["category"], ft.colors.GREY_200)

                    expense_list.controls.append(
                        ft.Container(
                            bgcolor=card_color,
                            padding=15,
                            border_radius=15,
                            shadow=ft.BoxShadow(
                                spread_radius=1,
                                blur_radius=10,
                                color=ft.colors.BLACK26,
                                offset=ft.Offset(0, 4)
                            ),
                            content=ft.Row(
                                [
                                    ft.Column(
                                        [
                                            ft.Text(exp["title"], size=16, weight="bold"),
                                            ft.Text(f"₹ {exp['amount']}"),
                                            ft.Text(exp["date"], size=12),
                                        ]
                                    ),
                                    ft.Row(
                                        [
                                            ft.IconButton(
                                                ft.icons.EDIT,
                                                icon_color=ft.colors.BLUE,
                                                on_click=lambda e, i=i: open_edit(i)
                                            ),
                                            ft.IconButton(
                                                ft.icons.DELETE,
                                                icon_color=ft.colors.RED,
                                                on_click=lambda e, i=i: delete_expense(i)
                                            )
                                        ]
                                    )
                                ],
                                alignment="spaceBetween"
                            )
                        )
                    )

                    

            total_text.value = f"Total: ₹ {total_amount}"
            page.update()

        # ---------------- DELETE EXPENSE ----------------
        def delete_expense(index):
            del data["users"][current_user["name"]]["expenses"][index]
            save_data(data)
            refresh()

        # ---------------- EDIT EXPENSE ----------------
        def open_edit(index):
            page.views.clear()
            page.views.append(edit_expense_view(index))
            page.update()

        search.on_change = lambda e: refresh()
        period_filter.on_change = lambda e: refresh()
        refresh()

        return ft.View(
            "/period",
            horizontal_alignment="center",
            controls=[
                ft.Container(
                    width=400,  
                    padding=20,
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text("Expenses View", size=28, weight="bold"),
                                    ft.Container(expand=True),
                                    ft.IconButton(
                                        ft.icons.ARROW_BACK,
                                        on_click=lambda e: page.go("/dashboard")
                                    )
                                ],
                                alignment="spaceBetween"
                            ),

                            search,
                            period_filter,
                            ft.ElevatedButton("Search / Refresh", on_click=lambda e: refresh()),
                            total_text,
                            expense_list,
                        ],
                        horizontal_alignment="center",
                        spacing=20
                    )
                )
            ]
        )


    # ---------- EDIT EXPENSE VIEW ----------
    def edit_expense_view(index):

        exp = data["users"][current_user["name"]]["expenses"][index]

        title = ft.TextField(label="Expense Name", value=exp["title"], width=300)
        amount = ft.TextField(label="Amount", value=str(exp["amount"]), width=300)
        category = ft.TextField(label="Category", value=exp["category"], width=300)
        date_picker = ft.DatePicker(value=datetime.strptime(exp["date"], "%Y-%m-%d"))
        page.overlay.append(date_picker)

        # SAVE CHANGES
        def save_edit(e):
            exp["title"] = title.value
            exp["amount"] = int(amount.value)
            exp["category"] = category.value
            exp["date"] = str(date_picker.value.date())
            save_data(data)
            # Instead of page.go, use routing function to update view
            route_change("/period")

        # BACK TO PERIOD VIEW
        def back(e):
            route_change("/period")

        return ft.View(
            "/edit",
            horizontal_alignment="center",
            controls=[
                ft.Container(
                    width=400,
                    padding=20,
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text("Edit Expense", size=28, weight="bold"),
                                    ft.Container(expand=True),
                                    ft.IconButton(
                                        ft.icons.ARROW_BACK,
                                        on_click=lambda e: page.go("/period")
                                    )
                                ],
                                alignment="spaceBetween"
                            ),

                            title,
                            amount,
                            category,
                            date_picker,

                            ft.ElevatedButton(
                                "Save Changes",
                                width=400,
                                on_click=save_edit
                            )
                        ],
                        spacing=20,
                        horizontal_alignment="center"
                    )
                )
            ]
        )



    # ---------- ROUTING ----------
    def route_change(route):
        page.views.clear()

        if page.route == "/":
            page.views.append(login_view())

        elif page.route == "/register":
            page.views.append(register_view())

        elif page.route == "/dashboard":
            page.views.append(dashboard_view())
            
        elif page.route == "/budget":
            page.views.append(budget_view())

        elif page.route == "/expense":
            page.views.append(expense_view())

        elif page.route == "/summary":
            page.views.append(unified_summary_view())
            
        elif page.route == "/period":
            page.views.append(period_view())

        elif page.route == "/change_password":
            page.views.append(change_password_view())
            

        page.update()
        
    page.on_route_change = route_change
    page.go("/")


ft.app(target=main)