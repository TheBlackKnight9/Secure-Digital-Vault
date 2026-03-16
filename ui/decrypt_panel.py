from __future__ import annotations

import tkinter as tk
from threading import Thread
from tkinter import filedialog, messagebox, simpledialog, ttk

from config import (
    SIGNATURE_INVALID_COLOR,
    SIGNATURE_VALID_COLOR,
    STATUS_ERROR,
    STATUS_INFO,
    STATUS_SUCCESS,
    STATUS_WARNING,
)
from engines.gpg_handler import SecureVaultService
from utils.errors import DecryptionError, ValidationError, VaultError
from utils.validators import require_gpg_file


class DecryptPanel(ttk.LabelFrame):
    def __init__(self, master: tk.Misc, service: SecureVaultService, log) -> None:
        super().__init__(master, text="Decrypt + Verify", padding=14)
        self.service = service
        self.log = log

        self.file_var = tk.StringVar()
        self.signature_var = tk.StringVar(value="Signature status: Pending")

        ttk.Label(self, text="Encrypted File (.gpg)").grid(row=0, column=0, sticky="w")
        ttk.Entry(self, textvariable=self.file_var, width=72).grid(
            row=1, column=0, sticky="ew", padx=(0, 8)
        )
        ttk.Button(self, text="Select File", command=self._pick_file).grid(
            row=1, column=1, sticky="ew"
        )

        self.decrypt_button = ttk.Button(
            self, text="Decrypt & Verify", command=self._decrypt_clicked
        )
        self.decrypt_button.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(14, 8))

        self.signature_label = ttk.Label(self, textvariable=self.signature_var)
        self.signature_label.grid(row=3, column=0, columnspan=2, sticky="w")

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)

    def _pick_file(self) -> None:
        selected = filedialog.askopenfilename(
            title="Select encrypted file",
            filetypes=[("GPG Files", "*.gpg"), ("All Files", "*.*")],
        )
        if selected:
            self.file_var.set(selected)
            self.log(f"Selected file for decryption: {selected}", STATUS_INFO)

    def set_busy(self, busy: bool) -> None:
        self.decrypt_button.configure(state="disabled" if busy else "normal")

    def _update_signature_ui(self, is_valid: bool, detail: str) -> None:
        if is_valid:
            self.signature_var.set(f"Signature status: VALID ({detail})")
            self.signature_label.configure(foreground=SIGNATURE_VALID_COLOR)
        else:
            self.signature_var.set(f"Signature status: INVALID ({detail})")
            self.signature_label.configure(foreground=SIGNATURE_INVALID_COLOR)

    def _decrypt_clicked(self) -> None:
        try:
            encrypted_path = require_gpg_file(self.file_var.get().strip())
            passphrase = simpledialog.askstring(
                "Decryption Passphrase",
                "Enter passphrase:",
                show="*",
                parent=self.winfo_toplevel(),
            )
            if passphrase is None:
                self.log("Decryption cancelled: passphrase prompt closed.", STATUS_WARNING)
                return

            self.set_busy(True)
            Thread(
                target=self._decrypt_worker,
                args=(encrypted_path, passphrase),
                daemon=True,
            ).start()
        except (ValidationError, VaultError, DecryptionError) as exc:
            self.log(str(exc), STATUS_ERROR)
            self._update_signature_ui(False, "Operation failed")
            messagebox.showerror("Decryption Error", str(exc))
        except Exception as exc:  # pragma: no cover - defensive for UI runtime
            self.log(f"Unexpected decryption error: {exc}", STATUS_ERROR)
            self._update_signature_ui(False, "Unexpected error")
            messagebox.showerror("Decryption Error", f"Unexpected error: {exc}")

    def _decrypt_worker(self, encrypted_path, passphrase: str) -> None:
        try:
            result = self.service.decrypt_and_verify(encrypted_path, passphrase)
            self.after(0, lambda: self._on_decrypt_success(result))
        except Exception as exc:
            self.after(0, lambda: self._on_decrypt_failure(exc))

    def _on_decrypt_success(self, result) -> None:
        signer = result.signer_username
        self._update_signature_ui(result.signature_valid, signer)

        if result.signature_valid:
            self.log("Signature verified successfully.", STATUS_SUCCESS)
        else:
            self.log(
                f"Signature verification failed or missing signature ({result.status_text}).",
                STATUS_ERROR,
            )

        self.log(f"File decrypted to: {result.output_path}", STATUS_SUCCESS)
        messagebox.showinfo("Decryption Complete", f"Output file:\n{result.output_path}")
        self.set_busy(False)

    def _on_decrypt_failure(self, exc: Exception) -> None:
        self.log(str(exc), STATUS_ERROR)
        self._update_signature_ui(False, "Operation failed")
        messagebox.showerror("Decryption Error", str(exc))
        self.set_busy(False)
