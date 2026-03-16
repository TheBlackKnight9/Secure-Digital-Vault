from pathlib import Path

from config import ENCRYPTED_EXTENSION
from utils.errors import ValidationError


def require_existing_file(path_text: str) -> Path:
    path = Path(path_text)
    if not path.exists() or not path.is_file():
        raise ValidationError(f"File not found: {path}")
    return path


def require_gpg_file(path_text: str) -> Path:
    path = require_existing_file(path_text)
    if path.suffix.lower() != ENCRYPTED_EXTENSION:
        raise ValidationError(f"Expected a '{ENCRYPTED_EXTENSION}' file.")
    return path


def build_decrypted_output_path(encrypted_path: Path) -> Path:
    """Create a collision-safe output name for decrypted content."""
    if encrypted_path.suffix.lower() == ENCRYPTED_EXTENSION:
        base = encrypted_path.with_suffix("")
    else:
        base = encrypted_path

    candidate = base
    index = 1
    while candidate.exists():
        # Insert "_decrypted_X" BEFORE the real file extension
        candidate = base.with_name(f"{base.stem}_decrypted_{index}{base.suffix}")
        index += 1
    return candidate
