"""The signing key: created once, outside the repository, readable with the written password."""

import base64
import datetime as dt
import sys
from pathlib import Path

import create_signing_key
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12


def run(monkeypatch: pytest.MonkeyPatch, folder: Path) -> int:
    monkeypatch.setattr(sys, "argv", ["create_signing_key.py", "--folder", str(folder)])
    return create_signing_key.main()


def test_the_key_is_created_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = tmp_path / "Trasa-klucz"

    assert run(monkeypatch, folder) == 0

    lines = (folder / "github-secrets.txt").read_text(encoding="utf-8").splitlines()
    values = {lines[0]: lines[1], lines[3]: lines[4]}
    password = values["ANDROID_KEYSTORE_PASSWORD"]
    keystore = (folder / "trasa.p12").read_bytes()
    assert base64.b64decode(values["ANDROID_KEYSTORE_BASE64"]) == keystore
    assert password not in capsys.readouterr().out

    stored = pkcs12.load_pkcs12(keystore, password.encode())
    assert stored.cert is not None
    assert stored.cert.friendly_name == b"trasa"
    assert isinstance(stored.key, rsa.RSAPrivateKey)
    assert stored.key.key_size >= 3072
    in_30_years = dt.datetime.now(dt.UTC) + dt.timedelta(days=30 * 365)
    assert stored.cert.certificate.not_valid_after_utc > in_30_years

    assert run(monkeypatch, folder) == 1
    assert (folder / "trasa.p12").read_bytes() == keystore


def test_the_key_never_lands_in_the_repository(monkeypatch: pytest.MonkeyPatch) -> None:
    folder = create_signing_key.REPOSITORY / "klucz"

    assert run(monkeypatch, folder) == 1
    assert not folder.exists()
