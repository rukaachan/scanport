from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import socket


@dataclass(frozen=True)
class PortScanResult:
    port: int
    service: str
    status: str
    banner: str = ""


def service_name(port: int) -> str:
    try:
        return socket.getservbyport(port)
    except OSError:
        return "unknown"


def read_banner(sock) -> str:
    try:
        return sock.recv(80).decode("utf-8", "ignore").replace("\r", " ").replace("\n", " ").strip()
    except OSError:
        return ""


def scan_port(host: str, port: int, timeout=0.5, socket_factory=socket.socket, service_lookup=service_name) -> PortScanResult:
    sock = None
    banner = ""
    try:
        sock = socket_factory(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        code = sock.connect_ex((host, port))
        status = "Open" if code == 0 else "Closed"
        if status == "Open":
            banner = read_banner(sock)
    except OSError:
        status = "Error"
    finally:
        if sock:
            sock.close()
    return PortScanResult(port, service_lookup(port), status, banner)


def scan_ports(host: str, ports, timeout=0.5, workers=50, scan_one=scan_port, stop_event=None):
    if stop_event and stop_event.is_set():
        return
    pool = ThreadPoolExecutor(max_workers=min(workers, max(1, len(ports))))
    try:
        futures = [pool.submit(scan_one, host, port, timeout=timeout) for port in ports]
        for future in as_completed(futures):
            if stop_event and stop_event.is_set():
                for pending in futures:
                    pending.cancel()
                pool.shutdown(wait=False, cancel_futures=True)
                return
            yield future.result()
    finally:
        pool.shutdown(wait=not (stop_event and stop_event.is_set()), cancel_futures=bool(stop_event and stop_event.is_set()))
