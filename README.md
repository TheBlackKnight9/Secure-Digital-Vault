# Secure Digital Vault

Secure Digital Vault is a Tkinter desktop app that integrates with GnuPG via `python-gnupg`.

## Features

- Lists available GPG private keys and lets you choose your identity.
- Encrypts files to `*.gpg` and signs in the same operation.
- Requests AES-256 during encryption using GPG args (`--cipher-algo AES256`).
- Decrypts files and verifies digital signatures.
- Shows signature status as valid (green) or invalid (red).
- Includes a status console with timestamped logs.

## Prerequisites

- Windows with GnuPG installed (`gpg --version` should work in terminal).
- Python 3.10+.

## Install

```powershell
pip install -r requirements.txt
```

## Run

```powershell
python main.py
```

## Build Windows EXE (PyInstaller)

```powershell
pyinstaller --clean --noconfirm vault.spec
```

The generated executable is in `dist/SecureDigitalVault/`.

## Notes on AES-256

The app passes `--cipher-algo AES256` during encryption. You can verify packets manually:

```powershell
gpg --list-packets <file>.gpg
```

Look for `Sym alg: 9` or `AES256` depending on GPG output format.

## Creating a Key

If you don't have a GPG key, you can generate one using:

```powershell
gpg --full-generate-key
```

Follow the prompts to select the key type (RSA and RSA is standard), size (e.g., 3072 or 4096), expiration date, and enter your user ID information (Name, Email) and a secure passphrase.

## Troubleshooting

- If no identities appear, make sure at least one secret key exists:

```powershell
gpg --list-secret-keys
```

- If decryption fails with bad passphrase, retry with the correct private-key passphrase.
- If signature shows invalid, the file may be unsigned, tampered, or signed by an unknown key.
