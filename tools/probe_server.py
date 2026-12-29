"""Small HTTPS server for probes 6 and 7. Run it on the computer:

    uv run python tools/probe_server.py

It prints an address and a certificate fingerprint and announces itself in the local
network. The certificate lives only as long as the server. The only answer it gives is
"this is the probe server", so it shares no data.
"""

import argparse
import contextlib
import datetime as dt
import ipaddress
import json
import os
import socket
import ssl
import sys
import tempfile
import threading
import time
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import ifaddr
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID
from zeroconf import IPVersion, ServiceInfo, Zeroconf

from trasa_core.probe_protocol import (
    DEFAULT_PORT,
    HEALTH_PATH,
    SERVER_NAME,
    SERVICE_TYPE,
    fingerprint_of,
    short_fingerprint,
)


class HealthHandler(BaseHTTPRequestHandler):
    """Answers the health check and nothing else."""

    server_version = SERVER_NAME
    sys_version = ""
    timeout = 5  # a silent client must not hold its thread forever

    def do_GET(self) -> None:
        found = self.path == HEALTH_PATH
        body = json.dumps({"app": SERVER_NAME} if found else {"error": "not found"}).encode()
        self.send_response(200 if found else 404)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 (inherited name)
        print(f"{time.strftime('%H:%M:%S')}  {self.client_address[0]}  {format % args}")


class ProbeHTTPServer(ThreadingHTTPServer):
    """Serves every client in its own thread, including the TLS handshake."""

    daemon_threads = True
    # On Windows this option would let another program take over the same port.
    allow_reuse_address = os.name != "nt"

    def handle_error(self, request: object, client_address: object) -> None:
        """A client that disconnects or refuses the certificate is normal here."""
        if not isinstance(sys.exception(), OSError):
            super().handle_error(request, client_address)  # type: ignore[arg-type]


@dataclass(frozen=True, slots=True)
class RunningServer:
    """What the phone needs to connect."""

    port: int
    fingerprint: str


@contextlib.contextmanager
def running_server(host: str = "", port: int = 0) -> Iterator[RunningServer]:
    """Serve in the background with a new certificate; port 0 picks a free port."""
    certificate, private_key = create_certificate()
    server = ProbeHTTPServer((host, port), HealthHandler)
    # Without the handshake here, a slow client blocks only its own thread.
    server.socket = _tls_context(certificate, private_key).wrap_socket(
        server.socket, server_side=True, do_handshake_on_connect=False
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        der = certificate.public_bytes(serialization.Encoding.DER)
        yield RunningServer(server.server_port, fingerprint_of(der))
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def create_certificate() -> tuple[x509.Certificate, ec.EllipticCurvePrivateKey]:
    """Create a self-signed certificate that is valid for a week."""
    private_key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, SERVER_NAME)])
    now = dt.datetime.now(dt.UTC)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - dt.timedelta(days=1))
        .not_valid_after(now + dt.timedelta(days=7))
        .sign(private_key, hashes.SHA256())
    )
    return certificate, private_key


def _tls_context(
    certificate: x509.Certificate, private_key: ec.EllipticCurvePrivateKey
) -> ssl.SSLContext:
    """`ssl` reads certificates only from files, so the key is on disk for a moment."""
    pem = private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ) + certificate.public_bytes(serialization.Encoding.PEM)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    with tempfile.TemporaryDirectory() as folder:
        chain = Path(folder, "server.pem")
        chain.write_bytes(pem)
        context.load_cert_chain(chain)
    return context


@contextlib.contextmanager
def announced(addresses: Sequence[str], port: int) -> Iterator[None]:
    """Announce the server in the local network with mDNS."""
    info = ServiceInfo(
        SERVICE_TYPE,
        f"{SERVER_NAME}.{SERVICE_TYPE}",
        port=port,
        server=f"{SERVER_NAME}.local.",
        parsed_addresses=list(addresses),
    )
    with Zeroconf(ip_version=IPVersion.V4Only) as zeroconf:
        zeroconf.register_service(info, allow_name_change=True)
        try:
            yield
        finally:
            zeroconf.unregister_service(info)


def local_addresses() -> list[str]:
    """IPv4 addresses a phone could use, starting with the network card in use."""
    found = [
        ipaddress.ip_address(str(ip.ip))
        for card in ifaddr.get_adapters()
        for ip in card.ips
        if ip.is_IPv4
    ]
    usable = [str(ip) for ip in found if not (ip.is_loopback or ip.is_link_local)]
    main = _address_in_use()
    return sorted(usable, key=lambda address: address != main)


def _address_in_use() -> str | None:
    """The address of the default route. Connecting UDP sends nothing."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("8.8.8.8", 53))
        except OSError:
            return None
        return str(probe.getsockname()[0])


def main() -> int:
    """Run the server until Ctrl+C."""
    parser = argparse.ArgumentParser(description="Serwer do prób 6 i 7 aplikacji Trasa")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="port HTTPS")
    port = parser.parse_args().port

    addresses = local_addresses()
    if not addresses:
        print("Komputer nie jest w żadnej sieci. Połącz go z domowym Wi-Fi i spróbuj ponownie.")
        return 1
    try:
        with running_server(port=port) as server, announced(addresses, server.port):
            print("Serwer prób działa.\n")
            print(f"  Adres:   {addresses[0]}:{server.port}")
            for other in addresses[1:]:
                print(f"           {other}:{server.port} (inna karta sieciowa)")
            print(f"  Odcisk:  {short_fingerprint(server.fingerprint)}\n")
            print("Jeśli Windows zapyta o zaporę, zezwól tylko w sieci prywatnej.")
            print("Zostaw to okno otwarte. Ctrl+C kończy pracę.\n")
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        print("Serwer zatrzymany.")
        return 0
    except OSError as error:
        print(f"Serwer nie ruszył: {error}")
        print(f"Jeśli port {port} jest zajęty, dodaj na przykład --port {port + 1}.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
