import tkinter as tk
from tkinter import ttk
import math
from .constants import PITS_PER_PLAYER, TOTAL_PITS, WIN_SCORE


class TopBar(tk.Frame):
    def __init__(self, parent, colors, on_start, on_new, on_stop, on_mode, on_theme, on_palette, mode_var, mode_label_var, level_value, theme_value, state_value):
        super().__init__(parent, bg=colors["bg"])
        self.colors = colors

        left = tk.Frame(self, bg=colors["bg"])
        left.pack(side="left", fill="x", expand=True)
        self.title_label = tk.Label(left, text="Awale", bg=colors["bg"], fg=colors["text"], font=("Helvetica", 22, "bold"))
        self.title_label.pack(anchor="w")
        self.mode_label = tk.Label(left, textvariable=mode_label_var, bg=colors["bg"], fg=colors["muted"], font=("Helvetica", 11))
        self.mode_label.pack(anchor="w")
        self.level_label = tk.Label(left, textvariable=level_value, bg=colors["bg"], fg=colors["muted"], font=("Helvetica", 11))
        self.level_label.pack(anchor="w")
        self.state_label = tk.Label(left, textvariable=state_value, bg=colors["bg"], fg=colors["accent"], font=("Helvetica", 11, "bold"))
        self.state_label.pack(anchor="w")

        right = tk.Frame(self, bg=colors["bg"])
        right.pack(side="right")
        self.btn_start = tk.Button(right, text="Commencer", command=on_start, bg=colors["accent"], fg="#ffffff", relief="flat", padx=12, pady=6)
        self.btn_start.pack(side="left", padx=6)
        self.btn_new = tk.Button(right, text="Nouveau jeu", command=on_new, bg=colors["accent2"], fg=colors["text"], relief="flat", padx=12, pady=6)
        self.btn_new.pack(side="left", padx=6)
        self.btn_stop = tk.Button(right, text="Arreter la partie", command=on_stop, bg=colors["warn"], fg="#ffffff", relief="flat", padx=12, pady=6)
        self.btn_stop.pack(side="left", padx=6)

        self.mode_combo = ttk.Combobox(right, textvariable=mode_var, state="readonly", values=["Deux joueurs", "Contre machine", "Entrainement"], width=14)
        self.mode_combo.pack(side="left", padx=6)
        self.mode_combo.bind("<<ComboboxSelected>>", on_mode)

        self.theme_combo = ttk.Combobox(right, textvariable=theme_value, state="readonly", values=[], width=12)
        self.theme_combo.pack(side="left", padx=6)
        self.theme_combo.bind("<<ComboboxSelected>>", on_theme)

        self.btn_palette = tk.Button(right, text="Palette", command=on_palette, bg=colors["accent2"], fg=colors["text"], relief="flat", padx=12, pady=6)
        self.btn_palette.pack(side="left", padx=6)

    def set_colors(self, colors):
        self.colors = colors
        self.configure(bg=colors["bg"])
        self.title_label.configure(bg=colors["bg"], fg=colors["text"])
        self.mode_label.configure(bg=colors["bg"], fg=colors["muted"])
        self.level_label.configure(bg=colors["bg"], fg=colors["muted"])
        self.state_label.configure(bg=colors["bg"], fg=colors["accent"])
        self.btn_start.configure(bg=colors["accent"], fg="#ffffff")
        self.btn_new.configure(bg=colors["accent2"], fg=colors["text"])
        self.btn_stop.configure(bg=colors["warn"], fg="#ffffff")
        self.btn_palette.configure(bg=colors["accent2"], fg=colors["text"])


class BoardView(tk.Frame):
    def __init__(self, parent, colors, on_pit_click):
        super().__init__(parent, bg=colors["bg"])
        self.colors = colors
        self.on_pit_click = on_pit_click
        self.canvas_cells = []
        self.seed_image = None
        self.hint_move = None
        self.flash_pit = None
        self.flash_color = None
        self.trail_pos = None
        self.state = None
        self.rules = None

        for r in range(2):
            row = tk.Frame(self, bg=colors["bg"])
            row.pack()
            for c in range(PITS_PER_PLAYER):
                pit = (PITS_PER_PLAYER + c) if r == 0 else c
                canvas = tk.Canvas(row, width=120, height=120, bg=colors["bg"], highlightthickness=0)
                canvas.pack(side="left", padx=6, pady=6)
                canvas.bind("<Button-1>", lambda e, p=pit: self.on_pit_click(p))
                self.canvas_cells.append(canvas)

    def set_assets(self, seed_image):
        self.seed_image = seed_image

    def set_state(self, state, rules, hint_move):
        self.state = state
        self.rules = rules
        self.hint_move = hint_move
        self._draw_all_pits()

    def flash(self, pit, color=None, duration=120):
        self.flash_pit = pit
        self.flash_color = color or self.colors["accent2"]
        self._draw_all_pits()
        self.after(duration, self._clear_flash)

    def trail(self, pit, duration=120):
        self.trail_pos = pit
        self._draw_all_pits()
        self.after(duration, self._clear_trail)

    def _clear_flash(self):
        self.flash_pit = None
        self.flash_color = None
        self._draw_all_pits()

    def _clear_trail(self):
        self.trail_pos = None
        self._draw_all_pits()
    def set_colors(self, colors):
        self.colors = colors
        self.configure(bg=colors["bg"])
        for c in self.canvas_cells:
            c.configure(bg=colors["bg"])
        self._draw_all_pits()

    def _display_index(self, pit):
        if pit >= PITS_PER_PLAYER:
            return pit - PITS_PER_PLAYER
        return pit + PITS_PER_PLAYER

    def _seed_positions(self, count):
        positions = []
        if count == 0:
            return positions
        radius = 34
        steps = min(count, 12)
        for i in range(steps):
            angle = 2 * math.pi * i / steps
            positions.append((60 + radius * math.cos(angle), 60 + radius * math.sin(angle)))
        remaining = count - steps
        if remaining > 0:
            for i in range(remaining):
                angle = 2 * math.pi * i / remaining
                positions.append((60 + 18 * math.cos(angle), 60 + 18 * math.sin(angle)))
        return positions

    def _draw_all_pits(self):
        if not self.state or not self.rules:
            return
        for pit in range(TOTAL_PITS):
            canvas = self.canvas_cells[self._display_index(pit)]
            canvas.delete("all")
            canvas.create_oval(8, 8, 112, 112, fill=self.colors["panel"], outline=self.colors["accent"], width=2)
            count = self.state.seeds[pit]
            canvas.create_text(18, 18, text=str(count), fill=self.colors["muted"], font=("Helvetica", 10, "bold"))
            coords = self._seed_positions(count)
            if self.seed_image:
                for (x, y) in coords:
                    canvas.create_image(x, y, image=self.seed_image)
            else:
                for (x, y) in coords:
                    canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill=self.colors["accent2"], outline="")

            if self.rules.is_own_pit(self.state.current_player, pit) and self.state.seeds[pit] > 0:
                canvas.create_oval(12, 12, 108, 108, outline=self.colors["ok"], width=2)
            if self.hint_move == pit:
                canvas.create_oval(16, 16, 104, 104, outline=self.colors["accent2"], width=2)
            if self.flash_pit == pit:
                canvas.create_oval(4, 4, 116, 116, outline=self.flash_color, width=3)
            if self.trail_pos == pit:
                canvas.create_oval(56, 56, 64, 64, fill=self.colors["accent"], outline="")


class InfoPanel(tk.Frame):
    def __init__(self, parent, colors):
        super().__init__(parent, bg=colors["panel"], padx=12, pady=12)
        self.colors = colors
        self.turn_text = tk.StringVar(value="Tour : Joueur 1")
        self.last_capture_text = tk.StringVar(value="Derniere capture : 0")
        self.timer_text = tk.StringVar(value="Temps : --")
        self.progress_text_p1 = tk.StringVar(value="0/25")
        self.progress_text_p2 = tk.StringVar(value="0/25")
        self.display_p1 = 0
        self.display_p2 = 0
        self.animating = False

        self.turn_label = tk.Label(self, textvariable=self.turn_text, bg=colors["panel"], fg=colors["text"], font=("Helvetica", 13, "bold"))
        self.turn_label.pack(anchor="w")
        self.capture_label = tk.Label(self, textvariable=self.last_capture_text, bg=colors["panel"], fg=colors["muted"], font=("Helvetica", 11))
        self.capture_label.pack(anchor="w", pady=(4, 10))
        self.timer_label = tk.Label(self, textvariable=self.timer_text, bg=colors["panel"], fg=colors["muted"], font=("Helvetica", 11))
        self.timer_label.pack(anchor="w", pady=(0, 10))

        tk.Label(self, text="Joueur 1", bg=colors["panel"], fg=colors["text"], font=("Helvetica", 11, "bold")).pack(anchor="w")
        self.progress_p1 = ttk.Progressbar(self, maximum=WIN_SCORE, length=180)
        self.progress_p1.pack(anchor="w", pady=4)
        self.progress_label_p1 = tk.Label(self, textvariable=self.progress_text_p1, bg=colors["panel"], fg=colors["muted"])
        self.progress_label_p1.pack(anchor="w", pady=(0, 10))

        tk.Label(self, text="Joueur 2", bg=colors["panel"], fg=colors["text"], font=("Helvetica", 11, "bold")).pack(anchor="w")
        self.progress_p2 = ttk.Progressbar(self, maximum=WIN_SCORE, length=180)
        self.progress_p2.pack(anchor="w", pady=4)
        self.progress_label_p2 = tk.Label(self, textvariable=self.progress_text_p2, bg=colors["panel"], fg=colors["muted"])
        self.progress_label_p2.pack(anchor="w")

    def set_colors(self, colors):
        self.colors = colors
        self.configure(bg=colors["panel"])
        self.turn_label.configure(bg=colors["panel"], fg=colors["text"])
        self.capture_label.configure(bg=colors["panel"], fg=colors["muted"])
        self.timer_label.configure(bg=colors["panel"], fg=colors["muted"])
        self.progress_label_p1.configure(bg=colors["panel"], fg=colors["muted"])
        self.progress_label_p2.configure(bg=colors["panel"], fg=colors["muted"])

    def update(self, state):
        self.turn_text.set(f"Tour : Joueur {state.current_player}")
        self.last_capture_text.set(f"Derniere capture : {state.last_capture}")
        if not self.animating:
            self.display_p1 = state.scores[1]
            self.display_p2 = state.scores[2]
            self.progress_p1["value"] = self.display_p1
            self.progress_p2["value"] = self.display_p2
            self.progress_text_p1.set(f"{self.display_p1}/{WIN_SCORE}")
            self.progress_text_p2.set(f"{self.display_p2}/{WIN_SCORE}")

    def set_score(self, player, value):
        if player == 1:
            self.display_p1 = value
            self.progress_p1["value"] = value
            self.progress_text_p1.set(f"{value}/{WIN_SCORE}")
        else:
            self.display_p2 = value
            self.progress_p2["value"] = value
            self.progress_text_p2.set(f"{value}/{WIN_SCORE}")

    def animate_score(self, player, target, step_delay=25):
        self.animating = True
        if player == 1:
            current = self.display_p1
        else:
            current = self.display_p2
        if current >= target:
            self.animating = False
            return
        self.set_score(player, current + 1)
        self.after(step_delay, lambda: self.animate_score(player, target, step_delay))


class CoachPanel(tk.Frame):
    def __init__(self, parent, colors, on_hint, on_buy_hint):
        super().__init__(parent, bg=colors["panel"], padx=12, pady=12)
        self.colors = colors
        self.coach_text = tk.StringVar(value="Coach : pret")
        tk.Label(self, text="Coach", bg=colors["panel"], fg=colors["text"], font=("Helvetica", 11, "bold")).pack(anchor="w")
        self.coach_label = tk.Label(self, textvariable=self.coach_text, bg=colors["panel"], fg=colors["muted"], font=("Helvetica", 10))
        self.coach_label.pack(anchor="w", pady=(4, 8))
        self.btn_hint = tk.Button(self, text="Astuce", command=on_hint, bg=colors["accent"], fg="#ffffff", relief="flat", padx=12, pady=6)
        self.btn_hint.pack(anchor="w")
        self.btn_buy = tk.Button(self, text="Acheter astuce (-2)", command=on_buy_hint, bg=colors["accent2"], fg=colors["text"], relief="flat", padx=12, pady=6)
        self.btn_buy.pack(anchor="w", pady=(6, 0))

    def set_colors(self, colors):
        self.colors = colors
        self.configure(bg=colors["panel"])
        self.coach_label.configure(bg=colors["panel"], fg=colors["muted"])
        self.btn_hint.configure(bg=colors["accent"], fg="#ffffff")
        self.btn_buy.configure(bg=colors["accent2"], fg=colors["text"])


class LevelPanel(tk.Frame):
    def __init__(self, parent, colors, on_select, on_reset):
        super().__init__(parent, bg=colors["panel"], padx=12, pady=12)
        self.colors = colors
        tk.Label(self, text="Niveaux", bg=colors["panel"], fg=colors["text"], font=("Helvetica", 11, "bold")).pack(anchor="w")
        self.level_list = tk.Listbox(self, height=8)
        self.level_list.pack(fill="x", pady=(6, 0))
        self.level_list.bind("<<ListboxSelect>>", on_select)
        self.btn_reset = tk.Button(self, text="Reinitialiser", command=on_reset, bg=colors["accent2"], fg=colors["text"], relief="flat", padx=12, pady=6)
        self.btn_reset.pack(anchor="w", pady=(8, 0))

    def set_colors(self, colors):
        self.colors = colors
        self.configure(bg=colors["panel"])
        self.btn_reset.configure(bg=colors["accent2"], fg=colors["text"])


class LogPanel(tk.Frame):
    def __init__(self, parent, colors):
        super().__init__(parent, bg=colors["panel"], padx=12, pady=12)
        tk.Label(self, text="Journal", bg=colors["panel"], fg=colors["text"], font=("Helvetica", 11, "bold")).pack(anchor="w")
        self.log = tk.Listbox(self, height=12)
        self.log.pack(fill="both", expand=True, pady=(6, 0))

    def set_colors(self, colors):
        self.configure(bg=colors["panel"])


class StatusBar(tk.Frame):
    def __init__(self, parent, colors):
        super().__init__(parent, bg=colors["bg"])
        self.status_text = tk.StringVar(value="Pret")
        self.label = tk.Label(self, textvariable=self.status_text, bg=colors["bg"], fg=colors["muted"])
        self.label.pack(anchor="w")

    def set_colors(self, colors):
        self.configure(bg=colors["bg"])
        self.label.configure(bg=colors["bg"], fg=colors["muted"])
