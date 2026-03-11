import tkinter as tk


class AlertManager:
    def __init__(self, root, colors):
        self.root = root
        self.colors = colors

    def set_colors(self, colors):
        self.colors = colors

    def toast(self, message, kind="info", duration=1500):
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        bg = self.colors["accent"] if kind == "info" else self.colors["warn"]
        frame = tk.Frame(win, bg=bg, padx=14, pady=10)
        frame.pack()
        tk.Label(frame, text=message, bg=bg, fg="#ffffff", font=("Helvetica", 11, "bold")).pack()
        self.root.update_idletasks()
        x = self.root.winfo_x() + self.root.winfo_width() - win.winfo_reqwidth() - 20
        y = self.root.winfo_y() + 20
        win.geometry(f"+{x}+{y}")
        win.after(duration, win.destroy)

    def modal(self, title, message, kind="info"):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        win.grab_set()
        bg = self.colors["panel"]
        header = self.colors["accent"] if kind == "info" else self.colors["warn"]
        tk.Frame(win, bg=header, height=8).pack(fill="x")
        body = tk.Frame(win, bg=bg, padx=20, pady=16)
        body.pack(fill="both", expand=True)
        tk.Label(body, text=title, bg=bg, fg=self.colors["text"], font=("Helvetica", 14, "bold")).pack(anchor="w")
        tk.Label(body, text=message, bg=bg, fg=self.colors["muted"], font=("Helvetica", 11)).pack(anchor="w", pady=(6, 12))
        btn = tk.Button(body, text="OK", command=win.destroy, bg=self.colors["accent"], fg="#ffffff", relief="flat", padx=14, pady=6)
        btn.pack(anchor="e")
        win.wait_window()

    def unlock_modal(self, title, current_level, next_level, on_continue):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        win.grab_set()
        bg = self.colors["panel"]
        header = self.colors["accent"]
        tk.Frame(win, bg=header, height=8).pack(fill="x")
        body = tk.Frame(win, bg=bg, padx=20, pady=16)
        body.pack(fill="both", expand=True)
        tk.Label(body, text=title, bg=bg, fg=self.colors["text"], font=("Helvetica", 14, "bold")).pack(anchor="w")
        tk.Label(body, text="Nouveau niveau debloque", bg=bg, fg=self.colors["muted"], font=("Helvetica", 11)).pack(anchor="w", pady=(6, 12))

        list_frame = tk.Frame(body, bg=bg)
        list_frame.pack(fill="x", pady=(0, 10))
        items = [f"Niveau {current_level}  [debloque]", f"Niveau {next_level}  [verrouille]"]
        rows = []
        for text in items:
            label = tk.Label(list_frame, text=text, bg=bg, fg=self.colors["muted"], font=("Helvetica", 11))
            label.pack(anchor="w")
            rows.append(label)

        def animate_unlock(step=0):
            if step == 0:
                rows[1].config(text=f"Niveau {next_level}  [deverrouillage...]", fg=self.colors["accent2"])
                win.after(120, lambda: animate_unlock(step + 1))
            elif step == 1:
                rows[1].config(text=f"Niveau {next_level}  [debloque]", fg=self.colors["ok"])
            else:
                return

        animate_unlock()

        btns = tk.Frame(body, bg=bg)
        btns.pack(fill="x")
        tk.Button(btns, text="Continuer", command=lambda: (win.destroy(), on_continue()), bg=self.colors["accent"], fg="#ffffff", relief="flat", padx=14, pady=6).pack(side="right", padx=(6, 0))
        tk.Button(btns, text="Fermer", command=win.destroy, bg=self.colors["accent2"], fg=self.colors["text"], relief="flat", padx=14, pady=6).pack(side="right")
        win.wait_window()
