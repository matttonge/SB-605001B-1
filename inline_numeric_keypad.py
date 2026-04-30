"""In-window touch numeric keypad for Linux/Pi stability."""
import tkinter as tk
from tkinter import ttk


class InlineNumericKeypad:
    _BTN_FONT = ("Segoe UI", 22, "bold")
    _ACT_FONT = ("Segoe UI", 18, "bold")
    _MIN_BTN = 72

    def __init__(self, parent, string_var, on_exit=None):
        self._owner = parent.winfo_toplevel()
        self._string_var = string_var
        self._on_exit = on_exit
        self._closed = False

        # Floating panel drawn inside Screen 2 to avoid Toplevel WM issues.
        self._panel = tk.Frame(self._owner, bd=2, relief=tk.RIDGE, bg="#d9d9d9")
        self._panel.place(relx=0.5, rely=0.52, anchor="center")

        outer = ttk.Frame(self._panel, padding=12)
        outer.pack(fill=tk.BOTH, expand=True)

        self._preview = ttk.Label(
            outer,
            textvariable=string_var,
            font=("Segoe UI", 20),
            anchor=tk.CENTER,
            relief=tk.SUNKEN,
            padding=(8, 10),
        )
        self._preview.pack(fill=tk.X, pady=(0, 10))

        pad = ttk.Frame(outer)
        pad.pack()

        digits = [
            ("7", 0, 0), ("8", 0, 1), ("9", 0, 2),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2),
            ("1", 2, 0), ("2", 2, 1), ("3", 2, 2),
        ]
        for text, r, c in digits:
            self._mk_btn(pad, text, r, c, lambda t=text: self._append(t))

        self._mk_btn(pad, ".", 3, 0, self._decimal)
        self._mk_btn(pad, "0", 3, 1, lambda: self._append("0"))
        self._mk_btn(pad, "⌫", 3, 2, self._backspace, font=self._ACT_FONT)

        row4 = ttk.Frame(outer)
        row4.pack(fill=tk.X, pady=(10, 0))
        self._mk_wide(row4, "Clear", self._clear, side=tk.LEFT, expand=True, padx=(0, 6))
        self._mk_wide(row4, "Exit", self._exit, side=tk.LEFT, expand=True, padx=(6, 0))

        self.lift()

    def _mk_btn(self, parent, text, row, col, command, font=None):
        f = font or self._BTN_FONT
        b = tk.Button(parent, text=text, font=f, width=3, height=1, command=command, takefocus=1)
        b.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        parent.grid_columnconfigure(col, minsize=self._MIN_BTN)
        parent.grid_rowconfigure(row, minsize=self._MIN_BTN)
        return b

    def _mk_wide(self, parent, text, command, side, expand, padx):
        b = tk.Button(parent, text=text, font=self._ACT_FONT, height=2, command=command, takefocus=1)
        b.pack(side=side, fill=tk.BOTH, expand=expand, padx=padx)
        return b

    def _edit_value(self):
        return (self._string_var.get() or "").strip()

    def _set_edit_value(self, s):
        self._string_var.set(s)

    def _append(self, ch):
        cur = self._edit_value()
        if cur == "0" and ch != ".":
            cur = ""
        self._set_edit_value(cur + ch)

    def _decimal(self):
        cur = self._edit_value()
        if "." in cur:
            return
        if not cur:
            cur = "0"
        self._set_edit_value(cur + ".")

    def _backspace(self):
        cur = self._edit_value()
        if cur:
            self._set_edit_value(cur[:-1])

    def _clear(self):
        self._set_edit_value("")

    def set_target(self, string_var, on_exit=None):
        self._string_var = string_var
        if on_exit is not None:
            self._on_exit = on_exit
        self._preview.configure(textvariable=string_var)
        self.lift()

    def winfo_exists(self):
        return int(self._panel.winfo_exists())

    def lift(self):
        self._panel.lift()

    def close_modal(self):
        self._exit()

    def _exit(self):
        if self._closed:
            return
        self._closed = True
        cb = self._on_exit
        try:
            self._panel.destroy()
        except tk.TclError:
            pass
        if cb:
            cb()
