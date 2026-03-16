from tkinter import messagebox

from engines.gpg_handler import SecureVaultService
from ui.main_window import VaultApp


def main() -> None:
    service = SecureVaultService()
    app = VaultApp(service)
    app.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # pragma: no cover - GUI app boundary
        messagebox.showerror("Fatal Error", f"Application failed to start:\n{exc}")
