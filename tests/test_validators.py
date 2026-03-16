from pathlib import Path

from utils.validators import build_decrypted_output_path


def test_build_decrypted_output_path_appends_suffix_when_file_exists(tmp_path: Path) -> None:
    encrypted = tmp_path / "demo.txt.gpg"
    encrypted.write_bytes(b"x")

    base_output = tmp_path / "demo.txt"
    base_output.write_bytes(b"existing")

    candidate = build_decrypted_output_path(encrypted)

    assert candidate.name.startswith("demo_decrypted_")
    assert candidate.suffix == ".txt"
    assert not candidate.exists()
