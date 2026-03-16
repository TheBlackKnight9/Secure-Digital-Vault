import tkinter as tk
from datetime import datetime
from tkinter import ttk

from config import STATUS_COLORS, STATUS_ERROR, STATUS_INFO, STATUS_SUCCESS, STATUS_WARNING


class StatusConsole(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.text = tk.Text(self, height=10, wrap="word", state="disabled", bg="#f7f8fa")
        self.scroll = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=self.scroll.set)

        self.text.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid(row=0, column=1, sticky="ns")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.text.tag_configure(STATUS_INFO, foreground=STATUS_COLORS[STATUS_INFO])
        self.text.tag_configure(STATUS_SUCCESS, foreground=STATUS_COLORS[STATUS_SUCCESS])
        self.text.tag_configure(STATUS_WARNING, foreground=STATUS_COLORS[STATUS_WARNING])
        self.text.tag_configure(STATUS_ERROR, foreground=STATUS_COLORS[STATUS_ERROR])

    def log(self, message: str, level: str = STATUS_INFO) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        line = f"[{timestamp}] {message}\n"
        self.text.configure(state="normal")
        self.text.insert("end", line, level)
        self.text.see("end")
        self.text.configure(state="disabled")

    def clear(self) -> None:
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")
