"""The connection of probes 6 and 7 against the real probe server."""

import socket
import threading
import time
from collections.abc import Callable, Iterator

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


def answer_without_tls(listener: socket.socket) -> None:
    connection, _ = listener.accept()
    with connection, connection.makefile("rb") as stream:
        # Read the whole first message. Closing with unread bytes resets the connection,
        # and Windows then throws away the answer that the client has not read yet.
        header = stream.read(5)
        stream.read(int.from_bytes(header[3:]))
        connection.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")


def hang_up(listener: socket.socket) -> None:
    connection, _ = listener.accept()
    with connection:
        connection.recv(1)  # the rest stays unread, so the system resets the connection


@pytest.mark.parametrize(
    ("server", "advice"),
    [(answer_without_tls, "nie rozmawia przez HTTPS"), (hang_up, "przerwał połączenie")],
)
def test_another_program_on_the_port_is_recognised(
    server: Callable[[socket.socket], None], advice: str
) -> None:
    with socket.create_server(("127.0.0.1", 0)) as listener:
        thread = threading.Thread(target=server, args=(listener,))
        thread.start()
        with pytest.raises(NetworkProbeError, match=advice):
            network.read_fingerprint(HostAddress("127.0.0.1", listener.getsockname()[1]))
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


def discovery(host: str | None = None, *, found: bool = False) -> network.Discovery:
    address = HostAddress("192.168.1.20") if found else None
    return network.Discovery(network.Search("sposób", host=host), address, 0.52)


@pytest.mark.parametrize(
    ("discoveries", "status", "summary"),
    [
        ([discovery(), discovery(found=True)], ProbeStatus.PASSED, "Komputer znaleziony"),
        ([discovery()], ProbeStatus.FAILED, "Połącz się z nim w próbie 6"),
        (
            [discovery(), discovery("192.168.1.20", found=True)],
            ProbeStatus.FAILED,
            "nie przepuszcza router albo telefon",
        ),
        ([discovery(), discovery("192.168.1.20")], ProbeStatus.FAILED, "zapora Windows"),
    ],
)
def test_discovery_says_what_is_in_the_way(
    discoveries: list[network.Discovery], status: ProbeStatus, summary: str
) -> None:
    result = network.judge_discovery(discoveries)

    assert result.status is status
    assert summary in result.summary
    assert result.details[0] == "sposób: brak odpowiedzi"


@pytest.fixture
def announced_server(monkeypatch: pytest.MonkeyPatch) -> Iterator[HostAddress]:
    """A probe server that announces itself like the one on the computer."""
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
        yield HostAddress(addresses[0], running.port)


def test_discovery_finds_the_announced_server(announced_server: HostAddress) -> None:
    found = network.discover(announced_server)

    assert network.judge_discovery(found).status is ProbeStatus.PASSED, found
    assert {one.address.port for one in found if one.address} == {announced_server.port}
    assert not any(one.search.host for one in found), "pytanie wprost jest już niepotrzebne"


def test_a_straight_question_works_when_the_network_loses_the_others(
    announced_server: HostAddress, monkeypatch: pytest.MonkeyPatch
) -> None:
    ask = network._look_for_server

    def ask_in_a_poor_network(search: network.Search) -> network.Discovery:
        return ask(search) if search.host else network.Discovery(search, None, 0.0)

    monkeypatch.setattr(network, "_look_for_server", ask_in_a_poor_network)

    found = network.discover(announced_server)

    assert found[-1].address is not None, found
    assert found[-1].address.port == announced_server.port
    assert "router albo telefon" in network.judge_discovery(found).summary


def test_an_error_of_the_system_is_not_called_silence(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*arguments: object, **options: object) -> None:
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(network, "Zeroconf", refuse)

    details = network.judge_discovery(network.discover()).details

    assert len(details) == len(network.SEARCHES)
    assert all(line.endswith("błąd: [Errno 1] Operation not permitted") for line in details)
