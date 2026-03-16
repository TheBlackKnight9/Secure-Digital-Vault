from __future__ import annotations

from dataclasses import dataclass
from typing import List

import gnupg

from utils.errors import GPGUnavailableError, IdentityError


@dataclass
class Identity:
    fingerprint: str
    keyid: str
    label: str
    email: str


class KeyManager:
    def __init__(self, gpg: gnupg.GPG) -> None:
        self.gpg = gpg

    def ensure_available(self) -> None:
        try:
            # A list operation is a practical startup check for binary/keyring access.
            self.gpg.list_keys(secret=True)
        except Exception as exc:  # pragma: no cover - depends on host environment
            raise GPGUnavailableError(
                "GnuPG is not available. Install GPG and ensure it is on PATH."
            ) from exc

    def list_identities(self) -> List[Identity]:
        try:
            keys = self.gpg.list_keys(secret=True)
        except Exception as exc:
            raise IdentityError("Unable to load private keys from your keyring.") from exc

        identities: List[Identity] = []
        for key in keys:
            if self._is_unusable(key):
                continue

            fingerprint = key.get("fingerprint", "")
            keyid = key.get("keyid", "")
            uid = (key.get("uids") or ["Unknown User"])[0]
            email = self._extract_email(uid)
            tail = fingerprint[-16:] if fingerprint else keyid
            label = f"{uid} | {tail}"

            identities.append(
                Identity(
                    fingerprint=fingerprint,
                    keyid=keyid,
                    label=label,
                    email=email,
                )
            )

        if not identities:
            raise IdentityError(
                "No usable private keys found. Create/import a secret key first."
            )
        return identities

    @staticmethod
    def _is_unusable(key: dict) -> bool:
        return bool(key.get("revoked") or key.get("expired") or key.get("disabled"))

    @staticmethod
    def _extract_email(uid: str) -> str:
        if "<" in uid and ">" in uid:
            return uid.split("<", maxsplit=1)[1].split(">", maxsplit=1)[0].strip()
        return ""
