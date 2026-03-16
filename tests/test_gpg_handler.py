from pathlib import Path

from engines.gpg_handler import SecureVaultService


class _FakeDecryptResult:
    ok = True
    valid = True
    signature_fingerprint = "ABCDEF"
    username = "Tester <tester@example.com>"
    status = "decryption ok"


class _FakeGPG:
    def decrypt_file(self, handle, passphrase, output):
        Path(output).write_bytes(b"hello")
        return _FakeDecryptResult()


def test_decrypt_and_verify_maps_signature_metadata(tmp_path: Path) -> None:
    encrypted = tmp_path / "sample.gpg"
    encrypted.write_bytes(b"data")

    service = SecureVaultService()
    service.gpg = _FakeGPG()

    result = service.decrypt_and_verify(encrypted, "passphrase")

    assert result.signature_valid is True
    assert result.signer_fingerprint == "ABCDEF"
    assert "Tester" in result.signer_username
    assert result.output_path.exists()
