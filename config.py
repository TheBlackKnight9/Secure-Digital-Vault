APP_TITLE = "Secure Digital Vault"
APP_GEOMETRY = "980x640"
ENCRYPTED_EXTENSION = ".gpg"

STATUS_INFO = "info"
STATUS_SUCCESS = "success"
STATUS_WARNING = "warning"
STATUS_ERROR = "error"

STATUS_COLORS = {
    STATUS_INFO: "#1f3c88",
    STATUS_SUCCESS: "#0b6e4f",
    STATUS_WARNING: "#7a4f01",
    STATUS_ERROR: "#b42318",
}

SIGNATURE_VALID_COLOR = "#0b6e4f"
SIGNATURE_INVALID_COLOR = "#b42318"

# Attempt to request AES-256 at operation level.
GPG_AES256_ARGS = ["--cipher-algo", "AES256"]
