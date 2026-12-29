"""What the application and the probe server on the computer agree on (probes 6 and 7)."""

import hashlib

SERVER_NAME = "trasa-probe"
SERVICE_TYPE = "_trasa-probe._tcp.local."
HEALTH_PATH = "/v1/health"
DEFAULT_PORT = 8443


def fingerprint_of(certificate: bytes) -> str:
    """SHA-256 of a certificate in DER form."""
    return hashlib.sha256(certificate).hexdigest()


def short_fingerprint(fingerprint: str) -> str:
    """The first 16 digits in groups of four, easy to compare on two screens."""
    digits = fingerprint[:16].upper()
    return " ".join(digits[start : start + 4] for start in range(0, len(digits), 4))
