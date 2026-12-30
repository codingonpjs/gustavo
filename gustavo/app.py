"""Terminal-inspired Tkinter entry screen for Gustavo."""

import tkinter as tk
import json
import os
from urllib import error, request


BG = "#0b1110"
PANEL = "#111a17"
GREEN = "#9ee493"
MUTED = "#71847a"
TEXT = "#e2eee6"
LINE = "#25342d"


class GustavoApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("gustavo — social toolkit")
        self.geometry("900x640")
        self.minsize(700, 500)
        self.configure(bg=BG)

        shell = tk.Frame(self, bg=BG, padx=34, pady=30)
        shell.pack(fill="both", expand=True)

        top = tk.Frame(shell, bg=BG)
        top.pack(fill="x")
        tk.Label(top, text="gustavo", fg=GREEN, bg=BG,
                 font=("TkFixedFont", 16, "bold")).pack(side="left")
        tk.Label(top, text="SOCIAL TOOLKIT  /  v0.1", fg=MUTED, bg=BG,
                 font=("TkFixedFont", 10)).pack(side="right", pady=4)

        tk.Frame(shell, bg=LINE, height=1).pack(fill="x", pady=(18, 0))
        body = tk.Frame(shell, bg=BG)
        body.pack(fill="both", expand=True, pady=24)

        panel = tk.Frame(body, bg=PANEL, highlightbackground=LINE,
                         highlightthickness=1)
        panel.place(relx=0.5, rely=0.5, anchor="center", width=570)
        terminal = tk.Frame(panel, bg=PANEL, padx=26, pady=24)
        terminal.pack(fill="both", expand=True)

        tk.Label(terminal, text="GUSTAVO // SOCIAL MEDIA SWISS KNIFE",
                 fg=GREEN, bg=PANEL, font=("TkFixedFont", 10, "bold")).pack(anchor="w")
        tk.Label(terminal, text="One workspace. Your channels.", fg=TEXT,
                 bg=PANEL, font=("TkFixedFont", 20, "bold")).pack(anchor="w", pady=(16, 4))
        tk.Label(terminal, text="Starting with Threads · built to expand",
                 fg=MUTED, bg=PANEL, font=("TkFixedFont", 10)).pack(anchor="w")

        tk.Frame(terminal, bg=LINE, height=1).pack(fill="x", pady=20)
        tk.Label(terminal, text="$ sign in to continue", fg=GREEN, bg=PANEL,
                 font=("TkFixedFont", 11)).pack(anchor="w", pady=(0, 16))

        form = tk.Frame(terminal, bg=PANEL)
        form.pack(fill="x")
        form.columnconfigure(1, weight=1)
        tk.Label(form, text="EMAIL", fg=MUTED, bg=PANEL,
                 font=("TkFixedFont", 9)).grid(row=0, column=0, sticky="w", padx=(0, 18), pady=7)
        entry_style = {
            "bg": PANEL,
            "fg": TEXT,
            "insertbackground": GREEN,
            "insertwidth": 2,
            "relief": "flat",
            "borderwidth": 0,
            "highlightthickness": 0,
            "font": ("TkFixedFont", 11),
        }
        self.email = tk.Entry(form, **entry_style)
        self.email.grid(row=0, column=1, sticky="ew", pady=7)
        tk.Label(form, text="PASSWORD", fg=MUTED, bg=PANEL,
                 font=("TkFixedFont", 9)).grid(row=1, column=0, sticky="w", padx=(0, 18), pady=7)
        self.password = tk.Entry(form, show="•", **entry_style)
        self.password.grid(row=1, column=1, sticky="ew", pady=7)
        self.password.bind("<Return>", lambda _event: self.sign_in())
        self.after_idle(self.email.focus_set)

        self.status = tk.Label(terminal, text="AUTH PROVIDER NOT CONFIGURED",
                               fg=MUTED, bg=PANEL, font=("TkFixedFont", 9))
        self.status.pack(anchor="w", pady=(14, 8))
        actions = tk.Frame(terminal, bg=PANEL)
        actions.pack(anchor="w")
        tk.Button(actions, text="[  SIGN IN  ]", command=self.sign_in,
                  bg=GREEN, fg=BG, activebackground="#b8f5aa", activeforeground=BG,
                  relief="flat", padx=18, pady=9, cursor="hand2",
                  font=("TkFixedFont", 10, "bold")).pack(side="left")
        tk.Button(actions, text="[ CREATE ACCOUNT ]", command=self.create_account,
                  bg=PANEL, fg=GREEN, activebackground=BG, activeforeground=TEXT,
                  relief="flat", padx=14, pady=9, cursor="hand2",
                  font=("TkFixedFont", 10)).pack(side="left", padx=(8, 0))

        tk.Frame(shell, bg=LINE, height=1).pack(fill="x", pady=(0, 12))
        tk.Label(shell, text="LOCAL SHELL  •  THREADS FIRST  •  MORE CHANNELS SOON",
                 fg=MUTED, bg=BG, font=("TkFixedFont", 9)).pack(anchor="w")

    def sign_in(self) -> None:
        self._send_auth("/login", "SIGNED IN")

    def create_account(self) -> None:
        self._send_auth("/register", "ACCOUNT CREATED — YOU CAN SIGN IN")

    def _send_auth(self, path: str, success_message: str) -> None:
        email = self.email.get().strip()
        password = self.password.get()
        if not email or not password:
            self.status.configure(text="ENTER YOUR EMAIL AND PASSWORD", fg="#e8bd76")
            return

        api_url = os.environ.get("GUSTAVO_API_URL", "http://127.0.0.1:8000").rstrip("/")
        payload = json.dumps({"email": email, "password": password}).encode("utf-8")
        req = request.Request(
            f"{api_url}{path}",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=8) as response:
                data = json.loads(response.read().decode("utf-8"))
            self.status.configure(text=data.get("message", success_message), fg=GREEN)
        except error.HTTPError as exc:
            try:
                data = json.loads(exc.read().decode("utf-8"))
                message = data.get("detail", "AUTHENTICATION FAILED")
            except (ValueError, UnicodeDecodeError):
                message = "AUTHENTICATION FAILED"
            self.status.configure(text=str(message).upper(), fg="#e8bd76")
        except (error.URLError, TimeoutError, OSError):
            self.status.configure(
                text="AUTH API UNAVAILABLE — START THE BACKEND AND CHECK DATABASE_URL",
                fg="#e8bd76",
            )


def run() -> None:
    GustavoApp().mainloop()

