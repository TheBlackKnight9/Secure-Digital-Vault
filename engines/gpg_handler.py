from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import gnupg

from config import GPG_AES256_ARGS
from engines.key_manager import Identity, KeyManager
from utils.errors import DecryptionError, EncryptionError
from utils.validators import build_decrypted_output_path


@dataclass
class DecryptResult:
    output_path: Path
    signature_valid: bool
    signer_fingerprint: str
    signer_username: str
    status_text: str


class SecureVaultService:
    def __init__(self, gnupg_home: Optional[str] = None) -> None:
        self.gpg = gnupg.GPG(gnupghome=gnupg_home)
        self.keys = KeyManager(self.gpg)

    def ensure_runtime(self) -> None:
        self.keys.ensure_available()

    def list_identities(self) -> list[Identity]:
        return self.keys.list_identities()

    def encrypt_and_sign(self, source_path: Path, identity: Identity, passphrase: str) -> Path:
        destination = source_path.with_suffix(source_path.suffix + ".gpg")

        with source_path.open("rb") as handle:
            result = self.gpg.encrypt_file(
                handle,
                recipients=[identity.fingerprint or identity.keyid],
                sign=identity.fingerprint or identity.keyid,
                passphrase=passphrase,
                output=str(destination),
                armor=False,
                always_trust=False,
                extra_args=GPG_AES256_ARGS,
            )

        if not result.ok:
            raise EncryptionError(f"Encryption failed: {result.status or 'Unknown error'}")
        return destination

    def decrypt_and_verify(self, encrypted_path: Path, passphrase: str) -> DecryptResult:
        output_path = build_decrypted_output_path(encrypted_path)

        with encrypted_path.open("rb") as handle:
            result = self.gpg.decrypt_file(
                handle,
                passphrase=passphrase,
                output=str(output_path),
            )

        if not result.ok:
            raise DecryptionError(f"Decryption failed: {result.status or 'Unknown error'}")

        signature_valid = bool(getattr(result, "valid", False))
        signer_fpr = (
            getattr(result, "signature_fingerprint", "")
            or getattr(result, "fingerprint", "")
            or ""
        )
        signer_name = getattr(result, "username", "") or "Unknown signer"
        status = getattr(result, "status", "")

        return DecryptResult(
            output_path=output_path,
            signature_valid=signature_valid,
            signer_fingerprint=signer_fpr,
            signer_username=signer_name,
            status_text=status,
        )
