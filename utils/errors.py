class VaultError(Exception):
    """Base application error for user-facing failures."""


class GPGUnavailableError(VaultError):
    """Raised when GnuPG is missing or cannot be executed."""


class IdentityError(VaultError):
    """Raised for identity/key selection failures."""


class EncryptionError(VaultError):
    """Raised when encryption/signing fails."""


class DecryptionError(VaultError):
    """Raised when decryption fails."""


class ValidationError(VaultError):
    """Raised for invalid user input or file constraints."""
