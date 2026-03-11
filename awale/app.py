import os
import random
import tkinter as tk
from tkinter import ttk

try:
    from PIL import Image, ImageTk
except Exception:
    Image = None
    ImageTk = None

from .constants import WIN_SCORE
from .themes import THEMES
from .storage import Storage
from .state import GameState
from .rules import GameRules
from .levels import LevelSystem
from .ai import AwaleAI
from .alerts import AlertManager
from .components import TopBar, BoardView, InfoPanel, CoachPanel, LevelPanel, LogPanel, StatusBar


DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "awale_progress.db"))


class AwaleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Awale")

        self.storage = Storage(DB_PATH)
        theme_name = self.storage.get("theme", "Sandstone")
        self.theme_name = theme_name if theme_name in THEMES else "Sandstone"
        self.colors = THEMES[self.theme_name].copy()
        self.root.configure(bg=self.colors["bg"])

        self.rules = GameRules()
        self.state = GameState()
        self.levels = LevelSystem(self.storage)
        self.ai = AwaleAI(self.rules)
        self.alerts = AlertManager(self.root, self.colors)

        self.mode = self.storage.get("mode", "two_players")
        if self.mode not in ("two_players", "vs_machine", "training"):
            self.mode = "two_players"

        self.busy = False
        self.hint_move = None
        self.pending_next_level = None
        self.seed_image = None

        self._build_layout()
        self._load_assets()
        self._apply_theme()
        self._update_ui()
        self.turn_timer_id = None
        self.turn_time_left = 0.0
        self.started = False

    def _build_layout(self):
        self.root.geometry("1020x600")
        self.root.minsize(980, 560)

        self.mode_text = tk.StringVar(value=self._mode_label())
        self.level_text = tk.StringVar(value=f"Niveau {self.levels.level}")
        self.state_text = tk.StringVar(value="Pret")
        self.mode_var = tk.StringVar(value=self._mode_combo_value())
        self.theme_var = tk.StringVar(value=self.theme_name)
        self.top_bar = TopBar(
            self.root,
            self.colors,
            self.start_game,
            self.new_game,
            self.stop_game,
            lambda e: self._on_mode_changed(),
            lambda e: self._on_theme_changed(),
            self._open_palette_editor,
            self.mode_var,
            self.mode_text,
            self.level_text,
            self.theme_var,
            self.state_text,
        )
        self.top_bar.pack(fill="x", padx=16, pady=10)
        self.top_bar.theme_combo.configure(values=list(THEMES.keys()))

        center = tk.Frame(self.root, bg=self.colors["bg"])
        center.pack(fill="both", expand=True, padx=16, pady=6)

        board_wrap = tk.Frame(center, bg=self.colors["bg"])
        board_wrap.pack(side="left", fill="both", expand=True)
        self.board = BoardView(board_wrap, self.colors, self.on_pit_click)
        self.board.pack(fill="both", expand=True, pady=8)

        side = tk.Frame(center, bg=self.colors["bg"])
        side.pack(side="right", fill="y", padx=(16, 0))

        self.info_panel = InfoPanel(side, self.colors)
        self.info_panel.pack(fill="x")

        self.coach_panel = CoachPanel(side, self.colors, self.show_hint, self.buy_hint)
        self.coach_panel.pack(fill="x", pady=(12, 0))

        self.level_panel = LevelPanel(side, self.colors, lambda e: self._on_level_selected(), self.reset_progress)
        self.level_panel.pack(fill="x", pady=(12, 0))

        self.log_panel = LogPanel(side, self.colors)
        self.log_panel.pack(fill="both", expand=True, pady=(12, 0))

        self.status_bar = StatusBar(self.root, self.colors)
        self.status_bar.pack(fill="x", padx=16, pady=8)

    def _apply_theme(self):
        self.root.configure(bg=self.colors["bg"])
        self.alerts.set_colors(self.colors)
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TProgressbar", troughcolor=self.colors["panel"], background=self.colors["accent"])

        self.top_bar.set_colors(self.colors)

        self.info_panel.set_colors(self.colors)
        self.coach_panel.set_colors(self.colors)
        self.level_panel.set_colors(self.colors)
        self.log_panel.set_colors(self.colors)
        self.status_bar.set_colors(self.colors)
        self.board.set_colors(self.colors)

        self.root.update_idletasks()

    def _load_assets(self):
        if Image is None or ImageTk is None:
            self.seed_image = None
            self.board.set_assets(self.seed_image)
            return
        try:
            img = Image.open(os.path.join(os.path.dirname(__file__), "..", "graine.png"))
            img = img.resize((22, 22), Image.LANCZOS)
            self.seed_image = ImageTk.PhotoImage(img)
        except Exception:
            self.seed_image = None
        self.board.set_assets(self.seed_image)

    def _mode_label(self):
        if self.mode == "vs_machine":
            return "Mode : Contre machine"
        if self.mode == "training":
            return "Mode : Entrainement"
        return "Mode : Deux joueurs"

    def _mode_combo_value(self):
        if self.mode == "vs_machine":
            return "Contre machine"
        if self.mode == "training":
            return "Entrainement"
        return "Deux joueurs"

    def _update_ui(self):
        self.info_panel.update(self.state)
        self.level_text.set(f"Niveau {self.levels.level}")
        self.mode_text.set(self._mode_label())
        self.mode_var.set(self._mode_combo_value())
        self.board.set_state(self.state, self.rules, self.hint_move)
        self._refresh_level_list()

    def _refresh_level_list(self):
        box = self.level_panel.level_list
        box.delete(0, tk.END)
        for lvl in self.levels.list_levels():
            if self.levels.is_locked(lvl):
                label = f"Niveau {lvl}  [VERROUILLE]"
            elif lvl == self.levels.level:
                label = f"Niveau {lvl}  [actuel]"
            else:
                label = f"Niveau {lvl}"
            box.insert(tk.END, label)
        try:
            box.select_set(self.levels.level - 1)
        except Exception:
            pass

    def log_event(self, text):
        self.log_panel.log.insert(0, text)
        if self.log_panel.log.size() > 200:
            self.log_panel.log.delete(200, tk.END)

    def set_status(self, text, kind="info"):
        self.status_bar.status_text.set(text)
        if kind == "warn":
            self.alerts.toast(text, kind="warn")

    def _on_mode_changed(self):
        label = self.mode_var.get()
        if label == "Contre machine":
            self.mode = "vs_machine"
        elif label == "Entrainement":
            self.mode = "training"
        else:
            self.mode = "two_players"
        self.storage.set("mode", self.mode)
        self.new_game()

    def _on_theme_changed(self):
        name = self.theme_var.get()
        if name in THEMES:
            self.theme_name = name
            self.colors = THEMES[name].copy()
            self.storage.set("theme", name)
            self._apply_theme()

    def _open_palette_editor(self):
        win = tk.Toplevel(self.root)
        win.title("Custom palette")
        win.transient(self.root)
        win.grab_set()
        body = tk.Frame(win, bg=self.colors["panel"], padx=16, pady=16)
        body.pack(fill="both", expand=True)

        tk.Label(body, text="Custom palette", bg=self.colors["panel"], fg=self.colors["text"], font=("Helvetica", 12, "bold")).pack(anchor="w")
        fields = [
            ("bg", "Background"),
            ("panel", "Panel"),
            ("accent", "Accent"),
            ("accent2", "Accent 2"),
            ("text", "Text"),
            ("muted", "Muted"),
            ("warn", "Warn"),
            ("ok", "OK"),
        ]
        entries = {}
        for key, label in fields:
            row = tk.Frame(body, bg=self.colors["panel"])
            row.pack(fill="x", pady=4)
            tk.Label(row, text=label, bg=self.colors["panel"], fg=self.colors["muted"], width=12, anchor="w").pack(side="left")
            ent = tk.Entry(row)
            ent.insert(0, THEMES["Custom"].get(key, self.colors.get(key)))
            ent.pack(side="left", fill="x", expand=True)
            entries[key] = ent

        def apply():
            for key in entries:
                THEMES["Custom"][key] = entries[key].get().strip() or THEMES["Custom"][key]
            self.theme_name = "Custom"
            self.colors = THEMES["Custom"].copy()
            self.theme_var.set("Custom")
            self.storage.set("theme", "Custom")
            self._apply_theme()
            win.destroy()

        btns = tk.Frame(body, bg=self.colors["panel"])
        btns.pack(fill="x", pady=(10, 0))
        tk.Button(btns, text="Apply", command=apply, bg=self.colors["accent"], fg="#ffffff", relief="flat", padx=12, pady=6).pack(side="right", padx=(6, 0))
        tk.Button(btns, text="Cancel", command=win.destroy, bg=self.colors["accent2"], fg=self.colors["text"], relief="flat", padx=12, pady=6).pack(side="right")
        win.wait_window()

    def _on_level_selected(self):
        sel = self.level_panel.level_list.curselection()
        if not sel:
            return
        level = sel[0] + 1
        if self.levels.is_locked(level):
            self.set_status("Niveau verrouille", "warn")
            return
        if level == self.levels.level:
            return
        self.levels.set_level(level)
        self.level_text.set(f"Niveau {self.levels.level}")
        self.new_game()

    def reset_progress(self):
        self.levels.unlocked_level = 1
        self.levels.set_level(1)
        self.levels.games_played = 0
        self.levels.persist()
        self.pending_next_level = None
        self._refresh_level_list()
        self.new_game()
        self.set_status("Progression reinitialisee")

    def stop_game(self):
        if self.state.game_over:
            return
        self.state.game_over = True
        self._stop_turn_timer()
        self.state_text.set("Pause")
        self.alerts.modal("Partie arretee", "La partie est arretee. Vous pouvez relancer.")
        self.new_game()

    def show_hint(self):
        if self.state.game_over or self.busy:
            return
        player = self.state.current_player
        scored = self.ai.score_moves(self.state.clone(), player, max(2, self.levels.ai_depth()))
        if not scored:
            self.coach_panel.coach_text.set("Coach : aucun coup")
            return
        top_moves = scored[:3]
        self.hint_move = top_moves[0][1]
        text = "Coach : " + ", ".join([f"trou {m} (s={int(s)})" for s, m in top_moves])
        self.coach_panel.coach_text.set(text)
        self.log_event(text)
        self.board.set_state(self.state, self.rules, self.hint_move)

    def buy_hint(self):
        if self.state.game_over or self.busy:
            return
        player = self.state.current_player
        cost = 2
        if self.state.scores[player] < cost:
            self.set_status("Pas assez de points pour acheter une astuce", "warn")
            return
        self.state.scores[player] -= cost
        self.info_panel.set_score(player, self.state.scores[player])
        self.log_event(f"J{player} a achete une astuce (-{cost})")
        self.show_hint()

    def new_game(self):
        self.state = GameState()
        self.hint_move = None
        self._update_ui()
        self.started = False
        self.info_panel.timer_text.set("Temps : --")
        self.state_text.set("Pret")
        self.set_status("Nouvelle partie. Cliquez sur Commencer.")
        if self.mode == "training":
            self.coach_panel.coach_text.set("Coach : pret")

    def on_pit_click(self, pit):
        if self.busy or self.state.game_over:
            return
        if not self.started:
            self.set_status("Cliquez sur Commencer", "warn")
            return
        if self.mode == "vs_machine" and self.state.current_player == 2:
            self.set_status("La machine reflechit", "info")
            return
        if not self.rules.is_own_pit(self.state.current_player, pit):
            self.set_status("Ce trou n'est pas a vous", "warn")
            return
        if self.state.seeds[pit] == 0:
            self.set_status("Ce trou est vide", "warn")
            return
        self.play_move(pit)

    def play_move(self, pit):
        self.busy = True
        player = self.state.current_player
        seeds_to_sow = self.state.seeds[pit]
        self.state.seeds[pit] = 0
        path = []
        pos = pit
        while seeds_to_sow > 0:
            pos = self.rules.next_pit(player, pos)
            if pos == pit:
                continue
            path.append(pos)
            seeds_to_sow -= 1
        self._animate_sowing(player, pit, path, 0)

    def _animate_sowing(self, player, pit, path, idx):
        delay = self.levels.animation_delay_ms()
        if idx < len(path):
            self.state.seeds[path[idx]] += 1
            self.board.set_state(self.state, self.rules, self.hint_move)
            self.board.flash(path[idx])
            self.board.trail(path[idx])
            self.root.after(delay, lambda: self._animate_sowing(player, pit, path, idx + 1))
            return

        last = path[-1] if path else pit
        captured = self.rules.capture(self.state, player, last)
        self.state.scores[player] += captured
        self.state.last_capture = captured
        self.state.last_move = (player, pit)
        self.state.turns += 1
        if self.rules.is_game_over(self.state):
            self.rules.collect_remaining(self.state)
            self.state.game_over = True
        self.state.current_player = 3 - player
        if captured > 0:
            prev = self.state.scores[player] - captured
            self.info_panel.set_score(player, prev)
            self.info_panel.animate_score(player, self.state.scores[player])
        self._update_ui()
        self.log_event(f"J{player} a joue trou {pit} | capture {captured}")
        self.busy = False
        self._start_turn_timer()

        if self.state.game_over:
            self.finish_game()
            return

        if self.mode == "vs_machine" and self.state.current_player == 2:
            self.root.after(400, self.ai_turn)
        elif self.mode == "training":
            self.show_hint()

    def ai_turn(self):
        if self.busy or self.state.game_over:
            return
        self._stop_turn_timer()
        move = self.ai.choose_move(self.state.clone(), 2, self.levels)
        if move is None:
            self.finish_game()
            return
        self.set_status("La machine a joue", "info")
        self.play_move(move)

    def finish_game(self):
        self.busy = False
        self._stop_turn_timer()
        p1 = self.state.scores[1]
        p2 = self.state.scores[2]
        if p1 > p2:
            winner = "Joueur 1"
            winner_player = 1
        elif p2 > p1:
            winner = "Joueur 2"
            winner_player = 2
        else:
            winner = "Egalite"
            winner_player = 0
        msg = f"Score final J1 {p1} - J2 {p2}. Gagnant : {winner}"
        self.alerts.modal("Fin de partie", msg)

        if winner_player != 0:
            if self.levels.level >= self.levels.unlocked_level:
                self.pending_next_level = self.levels.level + 1
                self.levels.unlock_next()
                self._refresh_level_list()
                self.alerts.unlock_modal("Niveau debloque", self.levels.level, self.pending_next_level, self._continue_to_next_level)
                return

        self.new_game()

    def _continue_to_next_level(self):
        if self.pending_next_level is not None:
            self.levels.set_level(self.pending_next_level)
            self.pending_next_level = None
        self.new_game()

    def _start_turn_timer(self):
        self._stop_turn_timer()
        if self.state.game_over or not self.started:
            return
        if self.mode == "vs_machine" and self.state.current_player == 2:
            self.info_panel.timer_text.set("Temps : --")
            return
        self.turn_time_left = self.levels.turn_time_limit()
        self.info_panel.timer_text.set(f"Temps : {self.turn_time_left:.1f}s")
        self.turn_timer_id = self.root.after(200, self._tick_timer)

    def _stop_turn_timer(self):
        if self.turn_timer_id is not None:
            self.root.after_cancel(self.turn_timer_id)
            self.turn_timer_id = None

    def _tick_timer(self):
        if self.busy or self.state.game_over:
            return
        self.turn_time_left -= 0.2
        if self.turn_time_left <= 0:
            self.info_panel.timer_text.set("Temps : 0.0s")
            self._auto_move_timeout()
            return
        self.info_panel.timer_text.set(f"Temps : {self.turn_time_left:.1f}s")
        self.turn_timer_id = self.root.after(200, self._tick_timer)

    def _auto_move_timeout(self):
        self._stop_turn_timer()
        player = self.state.current_player
        moves = self.rules.valid_moves(self.state, player)
        if not moves:
            self.finish_game()
            return
        self.set_status("Temps ecoule, coup automatique", "warn")
        self.play_move(random.choice(moves))

    def start_game(self):
        if self.started or self.state.game_over:
            return
        self.started = True
        self.state_text.set("En cours")
        self.set_status("Partie commencee")
        self._start_turn_timer()
        if self.mode == "vs_machine" and self.state.current_player == 2:
            self.root.after(400, self.ai_turn)
