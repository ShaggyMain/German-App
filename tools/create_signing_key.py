"""Create the key that signs every APK. Run it once, on your own computer:

    uv run python tools/create_signing_key.py

The files go to a folder outside the repository. Android accepts an update only when it is
signed with the same key, so keep a copy of the folder offline and never publish it.
"""

import argparse
import base64
import datetime as dt
import secrets
import sys
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import NameOID

REPOSITORY = Path(__file__).resolve().parents[1]
KEY_FILE = "trasa.p12"
SECRETS_FILE = "github-secrets.txt"
ALIAS = "trasa"  # .github/workflows/build.yml uses the same name
VALID_YEARS = 50


def create_keystore(password: str) -> bytes:
    """Return a PKCS#12 keystore, the default format of Java, with one signing key."""
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    name = x509.Name(
        [
            x509.NameAttribute(NameOID.COMMON_NAME, "Trasa"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "ShaggyMain"),
        ]
    )
    now = dt.datetime.now(dt.UTC)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - dt.timedelta(days=1))
        .not_valid_after(now + dt.timedelta(days=365 * VALID_YEARS))
        .sign(key, hashes.SHA256())
    )
    return pkcs12.serialize_key_and_certificates(
        ALIAS.encode(),
        key,
        certificate,
        None,
        serialization.BestAvailableEncryption(password.encode()),
    )


def main() -> int:
    """Write the key and the two values for GitHub Secrets."""
    parser = argparse.ArgumentParser(description="Tworzy klucz podpisu APK aplikacji Trasa")
    parser.add_argument(
        "--folder", type=Path, default=Path.home() / "Trasa-klucz", help="folder poza repozytorium"
    )
    folder: Path = parser.parse_args().folder.expanduser().resolve()

    if folder.is_relative_to(REPOSITORY):
        print("Klucz nie może leżeć w repozytorium. Wybierz inny folder.")
        return 1
    if (folder / KEY_FILE).exists():
        print(f"Klucz już istnieje: {folder / KEY_FILE}")
        print("Zostaje bez zmian, bo nowy klucz uniemożliwiłby aktualizację aplikacji.")
        return 1

    password = secrets.token_urlsafe(24)
    keystore = create_keystore(password)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    (folder / KEY_FILE).write_bytes(keystore)
    (folder / SECRETS_FILE).write_text(
        f"ANDROID_KEYSTORE_PASSWORD\n{password}\n\n"
        f"ANDROID_KEYSTORE_BASE64\n{base64.b64encode(keystore).decode()}\n",
        encoding="utf-8",
    )
    print(f"Klucz jest gotowy w folderze {folder}\n")
    print(f"1. Otwórz plik {SECRETS_FILE} i wpisz obie wartości na GitHub:")
    print("   Settings > Secrets and variables > Actions > New repository secret.")
    print("2. Skopiuj cały folder na pendrive albo do menedżera haseł.")
    print("3. Nikomu go nie wysyłaj, także w rozmowie z Claude.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
