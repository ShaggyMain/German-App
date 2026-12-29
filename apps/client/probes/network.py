"""Probes 6 and 7: a connection pinned to one certificate and finding the computer."""

import errno
import hmac
import http.client
import json
import socket
import ssl
import time
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from queue import Empty, SimpleQueue
from typing import Self

from zeroconf import IPVersion, ServiceBrowser, ServiceStateChange, Zeroconf

from trasa_core.diagnostics import ProbeResult, ProbeStatus, format_decimal
from trasa_core.probe_protocol import (
    DEFAULT_PORT,
    HEALTH_PATH,
    SERVER_NAME,
    SERVICE_TYPE,
    fingerprint_of,
)

TIMEOUT_SECONDS = 5.0
DISCOVERY_SECONDS = 4.0
_MAX_BODY_BYTES = 10_000


class NetworkProbeError(Exception):
    """A connection problem described in Polish, with advice what to do."""


class CertificateMismatchError(NetworkProbeError):
    """The server showed a different certificate than the pinned one."""


@dataclass(frozen=True, slots=True)
class HostAddress:
    """Address of the probe server on the computer."""

    host: str
    port: int = DEFAULT_PORT

    def __str__(self) -> str:
        return f"{self.host}:{self.port}"

    @classmethod
    def parse(cls, text: str) -> Self:
        """Read `host` or `host:port`, also when it was pasted with `https://`."""
        host, separator, port = text.strip().removeprefix("https://").rstrip("/").partition(":")
        if not host or any(char.isspace() or char == "/" for char in host):
            raise NetworkProbeError("Wpisz adres z ekranu komputera, na przykład 192.168.1.20")
        if not separator:
            return cls(host)
        if not (port.isascii() and port.isdecimal() and 0 < int(port) < 65536):
            raise NetworkProbeError("Po dwukropku powinien być numer portu, na przykład 8443")
        return cls(host, int(port))


class PinnedConnection(http.client.HTTPSConnection):
    """HTTPS that trusts exactly one certificate, no matter who signed it.

    The certificate is checked before the request is sent, so a stranger learns nothing.
    """

    def __init__(self, address: HostAddress, fingerprint: str) -> None:
        super().__init__(
            address.host, address.port, timeout=TIMEOUT_SECONDS, context=_tls_context()
        )
        self._fingerprint = fingerprint

    def connect(self) -> None:
        """Finish the TLS handshake and compare the certificate."""
        super().connect()
        if not hmac.compare_digest(_peer_fingerprint(self.sock), self._fingerprint):
            self.close()
            raise CertificateMismatchError("Komputer pokazał inny certyfikat, połączenie odrzucone")


def read_fingerprint(address: HostAddress) -> str:
    """Return the fingerprint the server shows. Nothing is trusted or sent yet."""
    try:
        with (
            socket.create_connection((address.host, address.port), TIMEOUT_SECONDS) as plain,
            _tls_context().wrap_socket(plain) as secure,
        ):
            return _peer_fingerprint(secure)
    except OSError as error:
        raise _explain(error) from error


def check_pinning(address: HostAddress, fingerprint: str) -> ProbeResult:
    """Probe 6: the right fingerprint must work and a wrong one must be refused."""
    version = _ask_for_health(address, fingerprint)
    wrong = ("0" if fingerprint[0] != "0" else "1") + fingerprint[1:]
    try:
        _ask_for_health(address, wrong)
    except CertificateMismatchError:
        return ProbeResult(
            ProbeStatus.PASSED, "Dobry odcisk przeszedł, zły został odrzucony", (version,)
        )
    return ProbeResult(ProbeStatus.FAILED, "Połączenie ze złym odciskiem też przeszło", (version,))


def _ask_for_health(address: HostAddress, fingerprint: str) -> str:
    """Send one request over a pinned connection and return the TLS version."""
    connection = PinnedConnection(address, fingerprint)
    try:
        connection.request("GET", HEALTH_PATH)
        version = connection.sock.version() or "TLS"
        response = connection.getresponse()
        body = json.loads(response.read(_MAX_BODY_BYTES))
    except OSError as error:
        raise _explain(error) from error
    except (http.client.HTTPException, ValueError) as error:
        raise NetworkProbeError("Pod tym adresem działa inny program") from error
    finally:
        connection.close()
    if response.status != 200 or not isinstance(body, dict) or body.get("app") != SERVER_NAME:
        raise NetworkProbeError("Pod tym adresem działa inny program")
    return str(version)


def _tls_context() -> ssl.SSLContext:
    """TLS without certificate authorities: the pinned fingerprint takes their place."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


def _peer_fingerprint(connection: ssl.SSLSocket) -> str:
    certificate = connection.getpeercert(binary_form=True)
    return fingerprint_of(certificate) if certificate else ""


def _explain(error: OSError) -> NetworkProbeError:
    """Turn a system error into advice."""
    if isinstance(error, ssl.SSLError):
        return NetworkProbeError("Serwer nie rozmawia przez HTTPS. Sprawdź numer portu.")
    if isinstance(error, TimeoutError):
        return NetworkProbeError(
            "Komputer nie odpowiada. Sprawdź, czy oba urządzenia są w tej samej sieci Wi-Fi "
            "i czy zapora Windows przepuszcza serwer w sieci prywatnej."
        )
    if isinstance(error, ConnectionRefusedError):
        return NetworkProbeError(
            "Komputer odpowiada, ale serwer prób nie działa. Uruchom tools/probe_server.py."
        )
    if isinstance(error, PermissionError):
        return NetworkProbeError("System nie pozwala aplikacji łączyć się z siecią lokalną.")
    if error.errno in {errno.ENETUNREACH, errno.EHOSTUNREACH}:
        return NetworkProbeError("Nie ma drogi do komputera. Włącz Wi-Fi i wybierz domową sieć.")
    if isinstance(error, socket.gaierror):
        return NetworkProbeError("Nie ma takiego adresu. Przepisz go z ekranu komputera.")
    return NetworkProbeError(f"Błąd sieci: {error}")


@dataclass(frozen=True, slots=True)
class Discovery:
    """Result of asking the local network in one of two ways."""

    method: str
    address: HostAddress | None
    seconds: float


def discover() -> tuple[Discovery, ...]:
    """Ask for the probe server in both ways at the same time.

    A direct answer comes back to the port that asked, so it needs no special permission.
    A multicast answer goes to everyone, and some phones drop it to save the battery.
    Stage 5 will use whichever works on the real phone.
    """
    methods = (("odpowiedź bezpośrednia", True), ("multicast", False))
    with ThreadPoolExecutor(len(methods)) as pool:
        return tuple(pool.map(lambda method: _look_for_server(*method), methods))


def judge_discovery(discoveries: Sequence[Discovery]) -> ProbeResult:
    """Probe 7: one working way is enough."""
    details = tuple(
        f"{found.method}: "
        + (f"{format_decimal(found.seconds)} s" if found.address else "brak odpowiedzi")
        for found in discoveries
    )
    if any(found.address for found in discoveries):
        summary = "Komputer znaleziony, adres jest wpisany w próbie 6"
        return ProbeResult(ProbeStatus.PASSED, summary, details)
    return ProbeResult(
        ProbeStatus.FAILED,
        "Nie widać komputera. Uruchom na nim tools/probe_server.py albo wpisz adres w próbie 6.",
        details,
    )


def _look_for_server(method: str, unicast: bool) -> Discovery:
    names: SimpleQueue[str] = SimpleQueue()

    def on_change(
        zeroconf: Zeroconf, service_type: str, name: str, state_change: ServiceStateChange
    ) -> None:
        if state_change is ServiceStateChange.Added:
            names.put(name)

    started = time.monotonic()
    address = None
    try:
        with Zeroconf(unicast=unicast, use_asyncio=False) as zeroconf:
            ServiceBrowser(zeroconf, SERVICE_TYPE, handlers=[on_change])
            name = names.get(timeout=DISCOVERY_SECONDS)
            info = zeroconf.get_service_info(SERVICE_TYPE, name)
            if info and info.port:
                address = _first_reachable(info.parsed_addresses(IPVersion.V4Only), info.port)
    except (Empty, OSError):
        address = None
    return Discovery(method, address, time.monotonic() - started)


def _first_reachable(hosts: Sequence[str], port: int) -> HostAddress | None:
    """A computer often has virtual network cards too, so check which address answers."""
    for host in hosts:
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return HostAddress(host, port)
        except OSError:
            continue
    return None
