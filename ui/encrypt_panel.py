from __future__ import annotations

import tkinter as tk
from threading import Thread
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

from config import STATUS_ERROR, STATUS_INFO, STATUS_SUCCESS, STATUS_WARNING
from engines.key_manager import Identity
from engines.gpg_handler import SecureVaultService
from utils.errors import EncryptionError, ValidationError, VaultError
from utils.validators import require_existing_file


class EncryptPanel(ttk.LabelFrame):
    def __init__(
        self,
        master: tk.Misc,
        service: SecureVaultService,
        get_identity,
        log,
    ) -> None:
        super().__init__(master, text="Encrypt + Sign", padding=14)
        self.service = service
        self.get_identity = get_identity
        self.log = log

        self.file_var = tk.StringVar()

        ttk.Label(self, text="File").grid(row=0, column=0, sticky="w")
        ttk.Entry(self, textvariable=self.file_var, width=72).grid(
            row=1, column=0, sticky="ew", padx=(0, 8)
        )
        ttk.Button(self, text="Select File", command=self._pick_file).grid(
            row=1, column=1, sticky="ew"
        )

        self.encrypt_button = ttk.Button(
            self, text="Encrypt File", command=self._encrypt_clicked
        )
        self.encrypt_button.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(14, 0))

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)

    def _pick_file(self) -> None:
        selected = filedialog.askopenfilename(title="Select file to encrypt")
        if selected:
            self.file_var.set(selected)
            self.log(f"Selected file for encryption: {selected}", STATUS_INFO)

    def set_busy(self, busy: bool) -> None:
        self.encrypt_button.configure(state="disabled" if busy else "normal")

    def _encrypt_clicked(self) -> None:
        try:
            file_path = require_existing_file(self.file_var.get().strip())
            identity: Identity = self.get_identity()
            passphrase = simpledialog.askstring(
                "Signing Passphrase",
                "Enter passphrase for your private key:",
                show="*",
                parent=self.winfo_toplevel(),
            )
            if passphrase is None:
                self.log("Encryption cancelled: passphrase prompt closed.", STATUS_WARNING)
                return

            self.set_busy(True)
            Thread(
                target=self._encrypt_worker,
                args=(file_path, identity, passphrase),
                daemon=True,
            ).start()
        except (ValidationError, VaultError, EncryptionError) as exc:
            self.log(str(exc), STATUS_ERROR)
            messagebox.showerror("Encryption Error", str(exc))
        except Exception as exc:  # pragma: no cover - defensive for UI runtime
            self.log(f"Unexpected encryption error: {exc}", STATUS_ERROR)
            messagebox.showerror("Encryption Error", f"Unexpected error: {exc}")

    def _encrypt_worker(self, file_path: Path, identity: Identity, passphrase: str) -> None:
        try:
            output = self.service.encrypt_and_sign(file_path, identity, passphrase)
            self.after(0, lambda: self._on_encrypt_success(output))
        except Exception as exc:
            self.after(0, lambda: self._on_encrypt_failure(exc))

    def _on_encrypt_success(self, output: Path) -> None:
        self.log(f"File encrypted successfully: {output}", STATUS_SUCCESS)
        messagebox.showinfo("Success", f"Encrypted file created:\n{output}")
        self.set_busy(False)

    def _on_encrypt_failure(self, exc: Exception) -> None:
        self.log(str(exc), STATUS_ERROR)
        messagebox.showerror("Encryption Error", str(exc))
        self.set_busy(False)
