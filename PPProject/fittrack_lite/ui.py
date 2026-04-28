import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from recipes import normalize_ingredients, get_all_available_ingredients
from tracker import FitTracker


class FitTrackApp(tk.Tk):
    def __init__(self, tracker: FitTracker) -> None:
        super().__init__()
        self.tracker = tracker
        self.title("FitTrack Lite")
        self.geometry("980x620")
        self.minsize(900, 560)
        self.configure(bg="#EEF2F7")

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#EEF2F7")
        self.style.configure("Card.TFrame", background="#FFFFFF")
        self.style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"), background="#FFFFFF")
        self.style.configure("Body.TLabel", font=("Segoe UI", 10), background="#FFFFFF")
        self.style.configure("Side.TFrame", background="#1F2A44")
        self.style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8))
        self.style.configure("Eat.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8))

        self.nav_buttons = {}
        self._build_layout()
        if self.tracker.get_profile().name.strip().lower() == "user":
            self._show_startup_profile_prompt()
        self.show_dashboard()

    def _show_startup_profile_prompt(self) -> None:
        profile = self.tracker.get_profile()

        dialog = tk.Toplevel(self)
        dialog.title("Profile Setup")
        dialog.geometry("460x700")
        dialog.configure(bg="#EEF2F7")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        dialog.focus_force()

        card = ttk.Frame(dialog, style="Card.TFrame", padding=18)
        card.pack(fill="both", expand=True, padx=12, pady=12)

        ttk.Label(card, text="Welcome to FitTrack Lite", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(
            card,
            text="Please enter your basic information before using the app.",
            style="Body.TLabel",
        ).pack(anchor="w", pady=(4, 12))

        fields = {
            "name": tk.StringVar(value=profile.name if profile.name != "User" else ""),
            "age": tk.StringVar(value=str(profile.age)),
            "height_cm": tk.StringVar(value=str(profile.height_cm)),
            "weight_kg": tk.StringVar(value=str(profile.weight_kg)),
            "goal": tk.StringVar(value=profile.goal),
            "calorie_target": tk.StringVar(value=str(profile.calorie_target)),
            "water_target_l": tk.StringVar(value=str(profile.water_target_l)),
            "workout_target_min": tk.StringVar(value=str(profile.workout_target_min)),
        }

        labels = {
            "name": "Name",
            "age": "Age",
            "height_cm": "Height (cm)",
            "weight_kg": "Weight (kg)",
            "goal": "Goal",
            "calorie_target": "Calorie Target (kcal)",
            "water_target_l": "Water Target (L)",
            "workout_target_min": "Workout Target (min)",
        }

        for key, label in labels.items():
            ttk.Label(card, text=label).pack(anchor="w")
            if key == "goal":
                goal_menu = ttk.Combobox(
                    card,
                    textvariable=fields["goal"],
                    values=["lose", "maintain", "gain"],
                    state="readonly",
                )
                goal_menu.pack(fill="x", pady=(3, 8))
            else:
                ttk.Entry(card, textvariable=fields[key]).pack(fill="x", pady=(3, 8))

        error_var = tk.StringVar(value="")
        tk.Label(card, textvariable=error_var, bg="#FFFFFF", fg="#B42318", font=("Segoe UI", 9, "bold")).pack(
            anchor="w",
            pady=(2, 8),
        )

        def submit_profile() -> None:
            try:
                payload = {
                    "name": fields["name"].get().strip(),
                    "age": int(fields["age"].get()),
                    "height_cm": float(fields["height_cm"].get()),
                    "weight_kg": float(fields["weight_kg"].get()),
                    "goal": fields["goal"].get().strip().lower(),
                    "calorie_target": int(fields["calorie_target"].get()),
                    "water_target_l": float(fields["water_target_l"].get()),
                    "workout_target_min": int(fields["workout_target_min"].get()),
                }
                if not payload["name"]:
                    raise ValueError("Name is required.")
                if payload["goal"] not in {"lose", "maintain", "gain"}:
                    raise ValueError("Goal must be lose, maintain, or gain.")
                if (
                    payload["age"] <= 0
                    or payload["height_cm"] <= 0
                    or payload["weight_kg"] <= 0
                    or payload["calorie_target"] <= 0
                    or payload["water_target_l"] <= 0
                    or payload["workout_target_min"] <= 0
                ):
                    raise ValueError("All numeric values must be positive.")

                self.tracker.update_profile(payload)
                dialog.destroy()
            except ValueError as exc:
                error_var.set(str(exc))

        ttk.Button(
            card,
            text="Save and Continue",
            command=submit_profile,
            style="Primary.TButton",
        ).pack(anchor="e", pady=(6, 0))

        dialog.protocol("WM_DELETE_WINDOW", lambda: None)
        self.wait_window(dialog)

    def _build_layout(self) -> None:
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        self.sidebar = ttk.Frame(container, style="Side.TFrame", width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = ttk.Frame(container)
        self.content.pack(side="right", fill="both", expand=True, padx=(12, 0))

        title = tk.Label(
            self.sidebar,
            text="FitTrack Lite",
            bg="#1F2A44",
            fg="#FFFFFF",
            font=("Segoe UI", 16, "bold"),
            pady=14,
        )
        title.pack(fill="x")
        subtitle = tk.Label(
            self.sidebar,
            text="Diet & Fitness Tracker",
            bg="#1F2A44",
            fg="#AFC1E4",
            font=("Segoe UI", 9),
            pady=2,
        )
        subtitle.pack(fill="x", pady=(0, 12))

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Add Water", self.show_add_water),
            ("Add Workout", self.show_add_workout),
            ("Recipes", self.show_recipes),
            ("Weekly Report", self.show_weekly_report),
            ("Profile", self.show_profile),
        ]
        for text, cmd in buttons:
            btn = tk.Button(
                self.sidebar,
                text=text,
                command=cmd,
                bg="#F5F7FB",
                fg="#1D2433",
                relief="flat",
                bd=0,
                highlightthickness=0,
                anchor="w",
                font=("Segoe UI", 10, "bold"),
                padx=14,
                pady=10,
                activebackground="#DCE5F5",
                activeforeground="#1D2433",
                cursor="hand2",
            )
            btn.pack(fill="x", padx=14, pady=6)
            self.nav_buttons[text] = btn

    def _set_active_nav(self, current: str) -> None:
        for name, btn in self.nav_buttons.items():
            if name == current:
                btn.configure(bg="#C9D8F2", fg="#111827")
            else:
                btn.configure(bg="#F5F7FB", fg="#1D2433")

    def _clear_content(self) -> None:
        for widget in self.content.winfo_children():
            widget.destroy()

    def _card(self, parent: tk.Widget, title: str, value: str) -> ttk.Frame:
        card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        ttk.Label(card, text=title, style="Body.TLabel").pack(anchor="w")
        ttk.Label(card, text=value, style="Title.TLabel").pack(anchor="w", pady=(8, 0))
        return card

    def _progress_row(
        self,
        parent: tk.Widget,
        label: str,
        current: float,
        target: float,
        unit: str,
        progress: float,
    ) -> None:
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=5)
        ttk.Label(row, text=label, style="Body.TLabel").pack(anchor="w")
        ttk.Label(
            row,
            text=f"{current:.2f} / {target:.2f} {unit}" if isinstance(current, float) else f"{current} / {target} {unit}",
            style="Body.TLabel",
        ).pack(anchor="w")
        bar = ttk.Progressbar(row, orient="horizontal", mode="determinate", maximum=100, value=progress * 100)
        bar.pack(fill="x", pady=(4, 0))

    def show_dashboard(self) -> None:
        self._set_active_nav("Dashboard")
        self._clear_content()
        metrics = self.tracker.get_dashboard_metrics()
        profile = metrics["profile"]
        day = metrics["day"]
        water_l = metrics["water_l"]

        top = ttk.Frame(self.content, style="Card.TFrame", padding=16)
        top.pack(fill="x")
        ttk.Label(top, text=f"Hello, {profile.name}", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(top, text="Today's progress", font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        cards = ttk.Frame(self.content)
        cards.pack(fill="x", pady=12)

        calorie_card = self._card(cards, "Calories", f"{day['calories']} / {profile.calorie_target} kcal")
        water_card = self._card(cards, "Water", f"{water_l:.2f} / {profile.water_target_l:.2f} L")
        workout_card = self._card(cards, "Workout", f"{day['workout_min']} / {profile.workout_target_min} min")

        calorie_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        water_card.grid(row=0, column=1, sticky="nsew", padx=8)
        workout_card.grid(row=0, column=2, sticky="nsew", padx=(8, 0))
        cards.columnconfigure((0, 1, 2), weight=1)

        status_frame = ttk.Frame(self.content, style="Card.TFrame", padding=16)
        status_frame.pack(fill="x", pady=16)
        status = "All daily goals met. Great job!" if metrics["goals_met"] else "You still have goals to complete today."
        ttk.Label(status_frame, text="Status", style="Body.TLabel").pack(anchor="w")
        ttk.Label(status_frame, text=status, style="Title.TLabel").pack(anchor="w", pady=(8, 0))

        lower = ttk.Frame(self.content)
        lower.pack(fill="both", expand=True)
        lower.columnconfigure((0, 1), weight=1)

        insights_card = ttk.Frame(lower, style="Card.TFrame", padding=16)
        insights_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ttk.Label(insights_card, text="Health Insights", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            insights_card,
            text=f"BMI: {metrics['bmi']} ({metrics['bmi_category']})",
            style="Body.TLabel",
        ).pack(anchor="w", pady=(8, 10))
        for idx, recommendation in enumerate(metrics["recommendations"], start=1):
            ttk.Label(insights_card, text=f"{idx}. {recommendation}", style="Body.TLabel", wraplength=360).pack(
                anchor="w",
                pady=2,
            )

        progress_card = ttk.Frame(lower, style="Card.TFrame", padding=16)
        progress_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ttk.Label(progress_card, text="Goal Progress", style="Title.TLabel").pack(anchor="w", pady=(0, 8))
        self._progress_row(
            progress_card,
            "Calories",
            float(day["calories"]),
            float(profile.calorie_target),
            "kcal",
            metrics["progress"]["calories"],
        )
        self._progress_row(
            progress_card,
            "Water",
            float(water_l),
            float(profile.water_target_l),
            "L",
            metrics["progress"]["water"],
        )
        self._progress_row(
            progress_card,
            "Workout",
            float(day["workout_min"]),
            float(profile.workout_target_min),
            "min",
            metrics["progress"]["workout"],
        )

    def show_add_meal(self) -> None:
        self._set_active_nav("Add Meal")
        self._clear_content()
        frame = ttk.Frame(self.content, style="Card.TFrame", padding=20)
        frame.pack(fill="x")
        ttk.Label(frame, text="Add Meal", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))

        name_var = tk.StringVar()
        cal_var = tk.StringVar()

        ttk.Label(frame, text="Meal Name").pack(anchor="w")
        ttk.Entry(frame, textvariable=name_var).pack(fill="x", pady=(4, 10))
        ttk.Label(frame, text="Calories").pack(anchor="w")
        ttk.Entry(frame, textvariable=cal_var).pack(fill="x", pady=(4, 12))

        def submit() -> None:
            try:
                meal_name = name_var.get().strip()
                calories = int(cal_var.get())
                if not meal_name or calories <= 0:
                    raise ValueError
                self.tracker.add_meal(meal_name, calories)
                messagebox.showinfo("Saved", "Meal added successfully.")
                self.show_dashboard()
            except ValueError:
                messagebox.showerror("Invalid input", "Please enter a meal name and a positive calorie value.")

        ttk.Button(frame, text="Save Meal", command=submit).pack(anchor="e")

    def show_add_water(self) -> None:
        self._set_active_nav("Add Water")
        self._clear_content()
        frame = ttk.Frame(self.content, style="Card.TFrame", padding=20)
        frame.pack(fill="x")
        ttk.Label(frame, text="Add Water Intake", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))

        water_var = tk.StringVar(value="250")
        ttk.Label(frame, text="Amount (ml)").pack(anchor="w")
        ttk.Entry(frame, textvariable=water_var).pack(fill="x", pady=(4, 12))

        def submit() -> None:
            try:
                amount_ml = int(water_var.get())
                if amount_ml <= 0:
                    raise ValueError
                self.tracker.add_water(amount_ml)
                messagebox.showinfo("Saved", "Water intake added successfully.")
                self.show_dashboard()
            except ValueError:
                messagebox.showerror("Invalid input", "Please enter a positive water amount in ml.")

        ttk.Button(frame, text="Save Water Intake", command=submit).pack(anchor="e")

    def show_add_workout(self) -> None:
        self._set_active_nav("Add Workout")
        self._clear_content()
        frame = ttk.Frame(self.content, style="Card.TFrame", padding=20)
        frame.pack(fill="x")
        ttk.Label(frame, text="Add Workout", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))

        type_var = tk.StringVar()
        dur_var = tk.StringVar()

        ttk.Label(frame, text="Workout Type").pack(anchor="w")
        ttk.Entry(frame, textvariable=type_var).pack(fill="x", pady=(4, 10))
        ttk.Label(frame, text="Duration (minutes)").pack(anchor="w")
        ttk.Entry(frame, textvariable=dur_var).pack(fill="x", pady=(4, 12))

        def submit() -> None:
            try:
                workout_type = type_var.get().strip()
                duration = int(dur_var.get())
                if not workout_type or duration <= 0:
                    raise ValueError
                self.tracker.add_workout(workout_type, duration)
                messagebox.showinfo("Saved", "Workout added successfully.")
                self.show_dashboard()
            except ValueError:
                messagebox.showerror("Invalid input", "Please enter a workout type and positive duration.")

        ttk.Button(frame, text="Save Workout", command=submit).pack(anchor="e")

    def show_weekly_report(self) -> None:
        self._set_active_nav("Weekly Report")
        self._clear_content()
        report = self.tracker.get_weekly_summary()

        top = ttk.Frame(self.content, style="Card.TFrame", padding=16)
        top.pack(fill="x")
        ttk.Label(top, text="Weekly Summary", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(
            top,
            text=(
                f"Avg calories: {report['average_calories']} | "
                f"Avg water: {report['average_water_l']} L | "
                f"Total workout: {report['total_workout_min']} min | "
                f"Days all goals met: {report['days_all_goals_met']}/7"
            ),
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(8, 2))

        table_wrap = ttk.Frame(self.content, style="Card.TFrame", padding=12)
        table_wrap.pack(fill="both", expand=True, pady=12)

        chart_wrap = ttk.Frame(table_wrap, style="Card.TFrame")
        chart_wrap.pack(fill="x", pady=(0, 12))
        ttk.Label(chart_wrap, text="7-Day Activity Chart (workout minutes)", style="Body.TLabel").pack(anchor="w")
        chart = tk.Canvas(chart_wrap, height=150, bg="#FFFFFF", highlightthickness=0)
        chart.pack(fill="x", pady=(6, 4))

        max_workout = max((row["workout_min"] for row in report["rows"]), default=1)
        target_workout = max(1, self.tracker.get_profile().workout_target_min)
        width = 700
        left, top, bottom = 20, 20, 130
        bar_w = 70
        gap = 18
        chart.create_line(left, bottom, width, bottom, fill="#C7D2E5")
        x = left + 10
        for row in report["rows"]:
            h = int((row["workout_min"] / max(max_workout, target_workout)) * (bottom - top))
            y0 = bottom - h
            color = "#62B66D" if row["workout_min"] >= target_workout else "#7A9CC6"
            chart.create_rectangle(x, y0, x + bar_w, bottom, fill=color, outline="")
            chart.create_text(x + bar_w / 2, bottom + 12, text=row["date"][5:], fill="#5A6270", font=("Segoe UI", 8))
            chart.create_text(x + bar_w / 2, y0 - 10, text=str(row["workout_min"]), fill="#3D4655", font=("Segoe UI", 8))
            x += bar_w + gap

        columns = ("date", "calories", "water_l", "workout_min", "all_goals_met")
        tree = ttk.Treeview(table_wrap, columns=columns, show="headings", height=10)
        tree.heading("date", text="Date")
        tree.heading("calories", text="Calories")
        tree.heading("water_l", text="Water (L)")
        tree.heading("workout_min", text="Workout (min)")
        tree.heading("all_goals_met", text="All Goals Met")
        for c in columns:
            tree.column(c, anchor="center")
        tree.pack(fill="both", expand=True)

        for row in report["rows"]:
            tree.insert(
                "",
                "end",
                values=(
                    row["date"],
                    row["calories"],
                    row["water_l"],
                    row["workout_min"],
                    "Yes" if row["all_goals_met"] else "No",
                ),
            )

    def show_recipes(self) -> None:
        self._set_active_nav("Recipes")
        self._clear_content()

        container = ttk.Frame(self.content, style="Card.TFrame", padding=20)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Recipe Finder", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(
            container,
            text="Enter ingredients you have at home (comma-separated).",
            style="Body.TLabel",
        ).pack(anchor="w", pady=(4, 10))

        ingredients_var = tk.StringVar()
        input_row = ttk.Frame(container, style="Card.TFrame")
        input_row.pack(fill="x")
        entry = ttk.Entry(input_row, textvariable=ingredients_var)
        entry.pack(side="left", fill="x", expand=True)
        all_ingredients = get_all_available_ingredients()

        suggestion_list = tk.Listbox(
            container,
            height=5,
            bg="#FFFFFF",
            fg="#1D2433",
            font=("Segoe UI", 10),
            relief="solid",
            borderwidth=1,
            selectbackground="#DCE5F5",
            selectforeground="#1D2433",
        )
        suggestion_list.pack(fill="x", pady=(6, 0))

        results_box = tk.Text(
            container,
            height=18,
            wrap="word",
            bg="#FFFFFF",
            fg="#1D2433",
            font=("Segoe UI", 10),
            relief="flat",
            padx=10,
            pady=10,
        )
        results_box.destroy()

        results_area = ttk.Frame(container, style="Card.TFrame")
        results_area.pack(fill="both", expand=True, pady=(12, 0))

        recipe_results_frame = ttk.Frame(results_area, style="Card.TFrame")
        recipe_results_frame.pack(fill="both", expand=True)

        history_label = ttk.Label(container, text="", style="Body.TLabel")
        history_label.pack(anchor="w", pady=(8, 0))

        def update_suggestions(*_: object) -> None:
            raw = ingredients_var.get()
            prefix = raw.split(",")[-1].strip().lower()
            suggestion_list.delete(0, tk.END)
            if not prefix:
                return
            matches = [item for item in all_ingredients if item.startswith(prefix)]
            for item in matches[:12]:
                suggestion_list.insert(tk.END, item)

        def apply_suggestion(_event: object | None = None) -> None:
            if not suggestion_list.curselection():
                return
            selected = suggestion_list.get(suggestion_list.curselection()[0])
            raw = ingredients_var.get()
            parts = [part.strip() for part in raw.split(",")]
            head = [part for part in parts[:-1] if part]
            new_text = ", ".join(head + [selected]) + ", "
            ingredients_var.set(new_text)
            suggestion_list.delete(0, tk.END)
            entry.focus_set()
            entry.icursor(tk.END)

        def focus_suggestions(_event: object | None = None) -> str | None:
            if suggestion_list.size() == 0:
                return None
            suggestion_list.focus_set()
            suggestion_list.selection_clear(0, tk.END)
            suggestion_list.selection_set(0)
            suggestion_list.activate(0)
            return "break"

        def apply_suggestion_click(_event: object | None = None) -> None:
            index = suggestion_list.nearest(_event.y) if _event else None
            if index is not None and index >= 0:
                suggestion_list.selection_clear(0, tk.END)
                suggestion_list.selection_set(index)
                suggestion_list.activate(index)
            apply_suggestion()

        def search_recipes() -> None:
            available = normalize_ingredients(ingredients_var.get())
            matches = self.tracker.find_recipes(available)
            for child in recipe_results_frame.winfo_children():
                child.destroy()

            if not available:
                ttk.Label(
                    recipe_results_frame,
                    text="Please enter at least one ingredient.",
                    style="Body.TLabel",
                ).pack(anchor="w", pady=6)
                return

            if not matches:
                ttk.Label(
                    recipe_results_frame,
                    text="No recipe contains all selected ingredients yet. Try a different combination.",
                    style="Body.TLabel",
                ).pack(anchor="w", pady=6)
                ttk.Button(
                    recipe_results_frame,
                    text="Add Custom Meal",
                    command=self.show_add_meal,
                ).pack(anchor="w", pady=(6, 0))
                return

            def eat_recipe(recipe_item: dict) -> None:
                self.tracker.add_meal(
                    meal_name=recipe_item["name"],
                    calories=int(recipe_item["calories"]),
                    source="recipe",
                )
                messagebox.showinfo("Added", f"Added {recipe_item['name']} ({recipe_item['calories']} kcal) to today's meals.")
                refresh_history()

            for idx, item in enumerate(matches, start=1):
                missing_text = ", ".join(item["missing"]) if item["missing"] else "None"
                card = ttk.Frame(recipe_results_frame, style="Card.TFrame", padding=10)
                card.pack(fill="x", pady=5)

                left = ttk.Frame(card, style="Card.TFrame")
                left.pack(side="left", anchor="n", padx=(0, 10))
                ttk.Button(
                    left,
                    text="Eat",
                    command=lambda r=item: eat_recipe(r),
                    style="Eat.TButton",
                ).pack(anchor="n")

                details = ttk.Frame(card, style="Card.TFrame")
                details.pack(side="left", fill="x", expand=True)
                ttk.Label(
                    details,
                    text=f"{idx}) {item['name']}  | {item['calories']} kcal  | Match: {item['score']}%",
                    style="Body.TLabel",
                ).pack(anchor="w")
                ttk.Label(details, text=f"Missing ingredients: {missing_text}", style="Body.TLabel").pack(anchor="w", pady=(2, 0))
                ttk.Label(details, text=f"Steps: {item['steps']}", style="Body.TLabel", wraplength=700).pack(anchor="w", pady=(2, 0))

        def refresh_history() -> None:
            rows = self.tracker.get_today_recipe_history()
            if not rows:
                history_label.configure(text="Today's eaten recipes: none yet")
                return
            preview = ", ".join(f"{r['meal_name']} ({r['calories']} kcal)" for r in rows[:4])
            history_label.configure(text=f"Today's eaten recipes: {preview}")

        ttk.Button(input_row, text="Find Recipes", command=search_recipes).pack(side="left", padx=(10, 0))
        entry.bind("<KeyRelease>", update_suggestions)
        entry.bind("<Down>", focus_suggestions)
        suggestion_list.bind("<Double-Button-1>", apply_suggestion)
        suggestion_list.bind("<ButtonRelease-1>", apply_suggestion_click)
        suggestion_list.bind("<Return>", apply_suggestion)
        ttk.Label(
            container,
            text="Tip: Example input -> egg, milk, tomato, bread, olive oil",
            style="Body.TLabel",
        ).pack(anchor="w", pady=(8, 0))
        refresh_history()

    def show_profile(self) -> None:
        self._set_active_nav("Profile")
        self._clear_content()
        profile = self.tracker.get_profile()
        users = self.tracker.list_users()
        active_user_id = self.tracker.get_active_user_id()

        frame = ttk.Frame(self.content, style="Card.TFrame", padding=20)
        frame.pack(fill="x")
        ttk.Label(frame, text="Profile & Daily Targets", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))

        user_controls = ttk.Frame(frame, style="Card.TFrame")
        user_controls.pack(fill="x", pady=(0, 12))

        ttk.Label(user_controls, text="Current User").pack(side="left")
        user_display_map = {f"{u['name']} ({u['user_id']})": u["user_id"] for u in users}
        user_var = tk.StringVar(
            value=next(
                (k for k, v in user_display_map.items() if v == active_user_id),
                list(user_display_map.keys())[0] if user_display_map else "",
            )
        )
        user_combo = ttk.Combobox(
            user_controls,
            textvariable=user_var,
            values=list(user_display_map.keys()),
            state="readonly",
            width=28,
        )
        user_combo.pack(side="left", padx=(8, 10))

        def switch_user() -> None:
            selected = user_var.get()
            user_id = user_display_map.get(selected)
            if not user_id:
                return
            self.tracker.switch_user(user_id)
            self.show_profile()

        def add_new_user() -> None:
            new_name = simpledialog.askstring("New User", "Enter new user name:", parent=self)
            if not new_name:
                return
            self.tracker.create_user(new_name)
            self.show_profile()

        def reset_user_data() -> None:
            confirm = messagebox.askyesno(
                "Reset Data",
                "Reset all data for the current user? This will clear meals, water, workouts, and targets.",
            )
            if not confirm:
                return
            self.tracker.reset_current_user_data()
            self.show_profile()

        ttk.Button(user_controls, text="Switch User", command=switch_user).pack(side="left", padx=(0, 8))
        ttk.Button(user_controls, text="Add New User", command=add_new_user).pack(side="left", padx=(0, 8))
        ttk.Button(user_controls, text="Reset Current User Data", command=reset_user_data).pack(side="left")

        fields = {
            "name": tk.StringVar(value=profile.name),
            "age": tk.StringVar(value=str(profile.age)),
            "height_cm": tk.StringVar(value=str(profile.height_cm)),
            "weight_kg": tk.StringVar(value=str(profile.weight_kg)),
            "goal": tk.StringVar(value=profile.goal),
            "calorie_target": tk.StringVar(value=str(profile.calorie_target)),
            "water_target_l": tk.StringVar(value=str(profile.water_target_l)),
            "workout_target_min": tk.StringVar(value=str(profile.workout_target_min)),
        }

        labels = {
            "name": "Name",
            "age": "Age",
            "height_cm": "Height (cm)",
            "weight_kg": "Weight (kg)",
            "goal": "Goal (lose/maintain/gain)",
            "calorie_target": "Calorie Target",
            "water_target_l": "Water Target (L)",
            "workout_target_min": "Workout Target (min)",
        }

        for key in labels:
            ttk.Label(frame, text=labels[key]).pack(anchor="w")
            if key == "goal":
                ttk.Combobox(
                    frame,
                    textvariable=fields["goal"],
                    values=["lose", "maintain", "gain"],
                    state="readonly",
                ).pack(fill="x", pady=(3, 8))
            else:
                ttk.Entry(frame, textvariable=fields[key]).pack(fill="x", pady=(3, 8))

        def save_profile() -> None:
            try:
                payload = {
                    "name": fields["name"].get().strip() or "User",
                    "age": int(fields["age"].get()),
                    "height_cm": float(fields["height_cm"].get()),
                    "weight_kg": float(fields["weight_kg"].get()),
                    "goal": fields["goal"].get().strip().lower() or "maintain",
                    "calorie_target": int(fields["calorie_target"].get()),
                    "water_target_l": float(fields["water_target_l"].get()),
                    "workout_target_min": int(fields["workout_target_min"].get()),
                }
                if payload["goal"] not in {"lose", "maintain", "gain"}:
                    raise ValueError
                if (
                    payload["age"] <= 0
                    or payload["height_cm"] <= 0
                    or payload["weight_kg"] <= 0
                    or payload["calorie_target"] <= 0
                    or payload["water_target_l"] <= 0
                    or payload["workout_target_min"] <= 0
                ):
                    raise ValueError
                self.tracker.update_profile(payload)
                messagebox.showinfo("Saved", "Profile updated successfully.")
                self.show_profile()
            except ValueError:
                messagebox.showerror("Invalid input", "Please enter valid positive numeric values.")

        ttk.Button(frame, text="Save Profile", command=save_profile).pack(anchor="e", pady=(6, 0))
