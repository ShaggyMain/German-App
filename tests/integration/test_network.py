"""The connection of probes 6 and 7 against the real probe server."""

import socket
import threading
import time
from collections.abc import Iterator

import probe_server
import pytest

from probes import network
from probes.network import (
    CertificateMismatchError,
    HostAddress,
    NetworkProbeError,
    PinnedConnection,
)
from trasa_core.diagnostics import ProbeStatus


@pytest.fixture(scope="module")
def server() -> Iterator[probe_server.RunningServer]:
    with probe_server.running_server("127.0.0.1") as running:
        yield running


@pytest.fixture
def address(server: probe_server.RunningServer) -> HostAddress:
    return HostAddress("127.0.0.1", server.port)


def test_the_shown_fingerprint_belongs_to_the_server(
    server: probe_server.RunningServer, address: HostAddress
) -> None:
    assert network.read_fingerprint(address) == server.fingerprint


def test_probe_passes_with_the_right_fingerprint(
    server: probe_server.RunningServer, address: HostAddress
) -> None:
    result = network.check_pinning(address, server.fingerprint)

    assert result.status is ProbeStatus.PASSED
    assert result.details == ("TLSv1.3",)


def test_a_wrong_fingerprint_is_refused_before_anything_is_sent(
    address: HostAddress, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(CertificateMismatchError):
        PinnedConnection(address, "0" * 64).request("GET", "/v1/health")

    assert "GET" not in capsys.readouterr().out


def test_a_server_with_another_certificate_is_refused(
    server: probe_server.RunningServer,
) -> None:
    with (
        probe_server.running_server("127.0.0.1") as stranger,
        pytest.raises(CertificateMismatchError),
    ):
        network.check_pinning(HostAddress("127.0.0.1", stranger.port), server.fingerprint)


def test_a_silent_client_does_not_block_the_server(address: HostAddress) -> None:
    with socket.create_connection((address.host, address.port)):
        assert network.read_fingerprint(address)


def test_nothing_listens() -> None:
    with socket.create_server(("127.0.0.1", 0)) as reserved:
        port = reserved.getsockname()[1]

    with pytest.raises(NetworkProbeError, match="serwer prób nie działa"):
        network.read_fingerprint(HostAddress("127.0.0.1", port))


def test_no_answer_ends_after_the_time_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(network, "TIMEOUT_SECONDS", 0.2)
    with socket.create_server(("127.0.0.1", 0)) as silent:
        started = time.monotonic()
        with pytest.raises(NetworkProbeError, match="Komputer nie odpowiada"):
            network.read_fingerprint(HostAddress("127.0.0.1", silent.getsockname()[1]))

    assert time.monotonic() - started < 2


def test_a_server_without_tls_is_recognised() -> None:
    def answer(listener: socket.socket) -> None:
        connection, _ = listener.accept()
        with connection:
            connection.recv(1024)
            connection.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")

    with socket.create_server(("127.0.0.1", 0)) as plain:
        thread = threading.Thread(target=answer, args=(plain,))
        thread.start()
        with pytest.raises(NetworkProbeError, match="nie rozmawia przez HTTPS"):
            network.read_fingerprint(HostAddress("127.0.0.1", plain.getsockname()[1]))
        thread.join()


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("192.168.1.20", HostAddress("192.168.1.20", 8443)),
        (" 192.168.1.20:9000 ", HostAddress("192.168.1.20", 9000)),
        ("https://komputer.local:8443/", HostAddress("komputer.local", 8443)),
    ],
)
def test_addresses_people_type(typed: str, expected: HostAddress) -> None:
    assert HostAddress.parse(typed) == expected


@pytest.mark.parametrize(
    "typed", ["", "  ", ":8443", "192.168.1.20:", "192.168.1.20:abc", "192.168.1.20:70000", "a b"]
)
def test_wrong_addresses_are_explained(typed: str) -> None:
    with pytest.raises(NetworkProbeError, match="na przykład"):
        HostAddress.parse(typed)


def test_discovery_without_a_server_says_what_to_do() -> None:
    result = network.judge_discovery([network.Discovery("multicast", None, 4.0)])

    assert result.status is ProbeStatus.FAILED
    assert "probe_server.py" in result.summary
    assert result.details == ("multicast: brak odpowiedzi",)


def test_discovery_finds_the_announced_server(monkeypatch: pytest.MonkeyPatch) -> None:
    addresses = probe_server.local_addresses()
    if not addresses:
        pytest.skip("this computer is not in any network")
    # A name of its own, so a real probe server in the same network does not answer.
    for module in (network, probe_server):
        monkeypatch.setattr(module, "SERVICE_TYPE", "_trasa-test._tcp.local.")
    with (
        probe_server.running_server() as running,
        probe_server.announced(addresses, running.port),
    ):
        found = network.discover()

    assert network.judge_discovery(found).status is ProbeStatus.PASSED, found
    assert {discovery.address.port for discovery in found if discovery.address} == {running.port}
