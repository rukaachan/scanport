import json
import socket
import threading
import unittest
from datetime import datetime

from scannerport.core import PortScanResult, scan_port, scan_ports
from scannerport.ports import PRESETS, parse_ports, validate_port_range
from scannerport.reports import to_csv, to_html, to_json
from scannerport.risk import risk_label
from scannerport.summary import filter_results, search_results, sort_results, summarize_results
from scannerport.targets import normalize_target
from scannerport_flet.state import export_filename, risk_color, scan_status_text, status_color


class FakeSocket:
    def __init__(self, connect_code, banner=b""):
        self.connect_code = connect_code
        self.banner = banner
        self.timeout = None
        self.closed = False

    def settimeout(self, timeout):
        self.timeout = timeout

    def connect_ex(self, address):
        return self.connect_code

    def recv(self, size):
        return self.banner

    def close(self):
        self.closed = True


class ScannerTests(unittest.TestCase):
    def test_common_ports_cover_basic_services(self):
        self.assertIn(80, PRESETS["Common"])
        self.assertIn(443, PRESETS["Web"])

    def test_parse_ports_accepts_list_and_ranges(self):
        self.assertEqual(parse_ports("22,80,8000-8002"), [22, 80, 8000, 8001, 8002])

    def test_validate_port_range_accepts_valid_range(self):
        self.assertEqual(validate_port_range("20", "25"), range(20, 26))

    def test_validate_port_range_rejects_invalid_range(self):
        with self.assertRaises(ValueError):
            validate_port_range("100", "20")

    def test_scan_port_marks_open_when_connect_succeeds(self):
        result = scan_port(
            "127.0.0.1",
            80,
            timeout=0.1,
            socket_factory=lambda *args: FakeSocket(0),
            service_lookup=lambda port: "http",
        )

        self.assertEqual(result, PortScanResult(80, "http", "Open"))

    def test_scan_port_marks_closed_when_connection_refused(self):
        result = scan_port(
            "127.0.0.1",
            81,
            timeout=0.1,
            socket_factory=lambda *args: FakeSocket(111),
            service_lookup=lambda port: "unknown",
        )

        self.assertEqual(result, PortScanResult(81, "unknown", "Closed"))

    def test_scan_port_marks_error_on_socket_error(self):
        def broken_socket(*args):
            raise socket.error("boom")

        result = scan_port(
            "127.0.0.1",
            82,
            timeout=0.1,
            socket_factory=broken_socket,
            service_lookup=lambda port: "unknown",
        )

        self.assertEqual(result, PortScanResult(82, "unknown", "Error"))

    def test_scan_ports_scans_every_port(self):
        results = list(scan_ports("127.0.0.1", [80, 81], scan_one=lambda host, port, timeout=0.5: PortScanResult(port, "x", "Open")))

        self.assertEqual([result.port for result in results], [80, 81])

    def test_scan_ports_stops_when_cancelled(self):
        stop = threading.Event()
        stop.set()

        self.assertEqual(list(scan_ports("127.0.0.1", [80], stop_event=stop)), [])

    def test_write_csv_writes_headers_and_results(self):
        rows = to_csv([PortScanResult(80, "http", "Open")])

        self.assertEqual(rows, "Port,Service,Status,Banner,Risk,Recommendation\r\n80,http,Open,,Web service,Review HTTPS and access controls\r\n")

    def test_filter_results_can_keep_only_open_ports(self):
        results = [PortScanResult(80, "http", "Open"), PortScanResult(81, "unknown", "Closed")]

        self.assertEqual(filter_results(results, open_only=True), [results[0]])

    def test_search_results_matches_port_service_status_or_banner(self):
        results = [PortScanResult(22, "ssh", "Open", "SSH"), PortScanResult(80, "http", "Closed", "")]

        self.assertEqual(search_results(results, "ssh"), [results[0]])

    def test_sort_results_sorts_by_status(self):
        results = [PortScanResult(80, "http", "Closed"), PortScanResult(22, "ssh", "Open")]

        self.assertEqual(sort_results(results, "status")[0].status, "Closed")

    def test_normalize_target_accepts_full_url(self):
        self.assertEqual(normalize_target("https://www.google.co.id/"), "www.google.co.id")

    def test_scan_port_reads_banner_for_open_port(self):
        result = scan_port(
            "127.0.0.1",
            22,
            timeout=0.1,
            socket_factory=lambda *args: FakeSocket(0, b"SSH-2.0-Test\r\n"),
            service_lookup=lambda port: "ssh",
        )

        self.assertEqual(result.banner, "SSH-2.0-Test")

    def test_summarize_results_counts_statuses(self):
        results = [PortScanResult(80, "http", "Open"), PortScanResult(81, "x", "Closed"), PortScanResult(82, "x", "Error")]

        self.assertEqual(summarize_results(results, 1.25), "Total: 3 | Open: 1 | Closed: 1 | Error: 1 | Time: 1.25s")

    def test_json_report_contains_results(self):
        data = json.loads(to_json("example.com", "93.184.216.34", [PortScanResult(22, "ssh", "Open")], 0.5))

        self.assertEqual(data["target"], "example.com")
        self.assertEqual(data["results"][0]["risk"], "Remote admin")

    def test_html_report_contains_summary_and_permission_warning(self):
        html = to_html("example.com", "93.184.216.34", [PortScanResult(22, "ssh", "Open")], 0.5)

        self.assertIn("Authorized systems only", html)
        self.assertIn("Remote admin", html)

    def test_risk_label_marks_telnet_high_risk(self):
        self.assertEqual(risk_label(23), ("High risk plaintext", "Disable Telnet; use SSH instead"))

    def test_flet_scan_status_text_includes_target_and_ip(self):
        self.assertEqual(scan_status_text("example.com", "93.184.216.34"), "Scanning example.com (93.184.216.34)")

    def test_flet_export_filename_uses_timestamp(self):
        now = datetime(2026, 6, 24, 19, 30)

        self.assertEqual(export_filename("csv", now), "scannerport_2026-06-24_1930.csv")

    def test_flet_status_color_maps_known_statuses(self):
        self.assertEqual(status_color("Open"), "#2F7D5C")
        self.assertEqual(status_color("Closed"), "#B85A5A")
        self.assertEqual(status_color("Other"), "#9A6A2F")

    def test_flet_risk_color_marks_sensitive_labels(self):
        self.assertEqual(risk_color("Database exposed"), "#9A6A2F")
        self.assertEqual(risk_color("Normal"), "#526173")


if __name__ == "__main__":
    unittest.main()
