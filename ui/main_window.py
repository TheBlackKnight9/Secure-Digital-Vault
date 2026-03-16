from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from config import APP_GEOMETRY, APP_TITLE, STATUS_ERROR, STATUS_INFO, STATUS_SUCCESS
from engines.key_manager import Identity
from engines.gpg_handler import SecureVaultService
from ui.decrypt_panel import DecryptPanel
from ui.encrypt_panel import EncryptPanel
from ui.status_console import StatusConsole
from utils.errors import VaultError


class VaultApp(tk.Tk):
    def __init__(self, service: SecureVaultService) -> None:
        super().__init__()
        self.service = service
        self.identities: list[Identity] = []
        self.identity_index_var = tk.StringVar()

        self.title(APP_TITLE)
        self.geometry(APP_GEOMETRY)
        self.minsize(900, 560)

        self._configure_style()
        self._build_layout()
        self._load_identities()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#eef2f7")
        style.configure("TLabel", background="#eef2f7")
        style.configure("TLabelframe", background="#eef2f7")
        style.configure("TLabelframe.Label", background="#eef2f7", font=("Segoe UI", 10, "bold"))

    def _build_layout(self) -> None:
        container = ttk.Frame(self, padding=16)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(2, weight=1)

        identity_frame = ttk.LabelFrame(container, text="Identity", padding=12)
        identity_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        identity_frame.columnconfigure(0, weight=1)

        self.identity_combo = ttk.Combobox(
            identity_frame,
            textvariable=self.identity_index_var,
            state="readonly",
            width=96,
        )
        self.identity_combo.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ttk.Button(identity_frame, text="Reload Keys", command=self._load_identities).grid(
            row=0, column=1, sticky="ew"
        )

        actions = ttk.Frame(container)
        actions.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        actions.columnconfigure(0, weight=1)

        self.encrypt_panel = EncryptPanel(
            actions,
            service=self.service,
            get_identity=self.get_selected_identity,
            log=self.log,
        )
        self.encrypt_panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.decrypt_panel = DecryptPanel(actions, service=self.service, log=self.log)
        self.decrypt_panel.grid(row=1, column=0, sticky="ew")

        console_frame = ttk.LabelFrame(container, text="Status Console", padding=8)
        console_frame.grid(row=2, column=0, sticky="nsew")
        console_frame.columnconfigure(0, weight=1)
        console_frame.rowconfigure(0, weight=1)

        self.console = StatusConsole(console_frame)
        self.console.grid(row=0, column=0, sticky="nsew")

    def _load_identities(self) -> None:
        try:
            self.service.ensure_runtime()
            self.identities = self.service.list_identities()
            labels = [identity.label for identity in self.identities]
            self.identity_combo.configure(values=labels)
            if labels:
                self.identity_combo.current(0)
            self.log(f"Loaded {len(labels)} identity key(s).", STATUS_SUCCESS)
        except VaultError as exc:
            self.log(str(exc), STATUS_ERROR)
            messagebox.showerror("Identity Error", str(exc))

    def get_selected_identity(self) -> Identity:
        index = self.identity_combo.current()
        if index < 0 or index >= len(self.identities):
            raise VaultError("Select an identity before running this action.")
        identity = self.identities[index]
        self.log(f"Using identity: {identity.label}", STATUS_INFO)
        return identity

    def log(self, message: str, level: str = STATUS_INFO) -> None:
        self.console.log(message, level)
