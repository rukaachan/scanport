import threading
import time

import flet as ft

from scannerport.core import PortScanResult, scan_ports
from scannerport.history import load_history, save_history
from scannerport.ports import PRESETS, parse_ports, validate_port_range
from scannerport.reports import to_csv, to_html, to_json
from scannerport.risk import risk_label
from scannerport.summary import filter_results, search_results, summarize_results
from scannerport.targets import resolve_target
from scannerport_flet.controls import card, heading, muted
from scannerport_flet.state import export_filename, risk_color, scan_status_text, status_color
from scannerport_flet.theme import COLORS, SPACING

TIMEOUTS = {"Fast": 0.2, "Normal": 0.5, "Deep": 1.5}


def main(page: ft.Page) -> None:
    page.title = "ScannerPort"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 24
    page.bgcolor = COLORS["background"]
    results: list[PortScanResult] = []
    stop_event = threading.Event()
    scan_started = 0.0
    scan_total = 0
    target_host = ""
    target_ip = ""

    target = ft.TextField(label="Target", hint_text="Domain, IP, or URL", expand=True)
    preset = ft.Dropdown(label="Preset", value="Common", options=[ft.dropdown.Option(name) for name in ["None", *PRESETS]])
    timeout = ft.Dropdown(label="Timeout", value="Normal", options=[ft.dropdown.Option(name) for name in TIMEOUTS])
    start_port = ft.TextField(label="Start", width=120)
    end_port = ft.TextField(label="End", width=120)
    port_list = ft.TextField(label="Port list", hint_text="22,80,443,8000-8010", expand=True)
    open_only = ft.Checkbox(label="Open only")
    search = ft.TextField(label="Search results", expand=True)
    progress = ft.ProgressBar(value=0, color=COLORS["primary"], bgcolor=COLORS["progress_bg"])
    status = muted("Ready")
    summary = muted("Total: 0 | Open: 0 | Closed: 0 | Error: 0 | Time: 0.00s")
    table = ft.DataTable(expand=True, columns=[ft.DataColumn(label=name) for name in ["Port", "Service", "Status", "Banner", "Risk"]], rows=[])
    history_table = ft.DataTable(expand=True, columns=[ft.DataColumn(label=name) for name in ["Time", "Target", "IP", "Summary"]], rows=[])

    def selected_ports() -> list[int]:
        ports = set(PRESETS.get(preset.value or "", []))
        if start_port.value or end_port.value:
            ports.update(validate_port_range(start_port.value or "", end_port.value or ""))
        if port_list.value and port_list.value.strip():
            ports.update(parse_ports(port_list.value))
        if not ports:
            raise ValueError("Choose preset, range, or port list")
        return sorted(ports)

    def refresh_table(_=None) -> None:
        rows = search_results(filter_results(results, bool(open_only.value)), search.value or "")
        table.rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(str(result.port))),
                    ft.DataCell(ft.Text(result.service)),
                    ft.DataCell(ft.Text(result.status, color=status_color(result.status))),
                    ft.DataCell(ft.Text(result.banner[:40])),
                    ft.DataCell(ft.Text(risk_label(result.port)[0], color=risk_color(risk_label(result.port)[0]))),
                ]
            )
            for result in rows
        ]
        page.update()

    def refresh_history(_=None) -> None:
        history_table.rows = [
            ft.DataRow(cells=[ft.DataCell(ft.Text(str(item.get(key, "")))) for key in ["time", "target", "ip", "summary"]])
            for item in load_history("scan_history.json")
        ]
        page.update()

    def finish(stopped: bool) -> None:
        duration = time.perf_counter() - scan_started
        status.value = "Stopped" if stopped else "Done"
        summary.value = summarize_results(results, duration)
        progress.value = len(results) / max(1, scan_total)
        save_history("scan_history.json", target_host, target_ip, summary.value)
        refresh_history()
        page.update()

    def worker(host: str, ports: list[int]) -> None:
        for result in scan_ports(host, ports, timeout=TIMEOUTS[timeout.value or "Normal"], stop_event=stop_event):
            if stop_event.is_set():
                break
            results.append(result)
            progress.value = len(results) / max(1, scan_total)
            refresh_table()
        finish(stop_event.is_set())

    def start_scan(_=None) -> None:
        nonlocal scan_started, scan_total, target_host, target_ip
        try:
            target_host, target_ip = resolve_target(target.value or "")
            ports = selected_ports()
        except (OSError, ValueError) as exc:
            status.value = str(exc)
            page.update()
            return
        results.clear()
        stop_event.clear()
        scan_total = len(ports)
        scan_started = time.perf_counter()
        progress.value = 0
        status.value = scan_status_text(target_host, target_ip)
        refresh_table()
        threading.Thread(target=worker, args=(target_ip, ports), daemon=True).start()

    def stop_scan(_=None) -> None:
        stop_event.set()
        status.value = "Stopping..."
        page.update()

    def export_report(kind: str) -> None:
        if not results:
            status.value = "No results to export"
            page.update()
            return
        path = export_filename(kind)
        duration = time.perf_counter() - scan_started
        writers = {"csv": to_csv, "json": lambda rows: to_json(target_host, target_ip, rows, duration), "html": lambda rows: to_html(target_host, target_ip, rows, duration)}
        with open(path, "w", encoding="utf-8", newline="") as file:
            file.write(writers[kind](results))
        status.value = f"Saved {path}"
        page.update()

    open_only.on_change = refresh_table
    search.on_change = refresh_table
    refresh_history()
    scan_panel = ft.Column(
        [
            card(ft.Column([target, ft.Row([preset, timeout, start_port, end_port]), port_list, open_only])),
            ft.Row([ft.FilledButton("Scan", on_click=start_scan), ft.OutlinedButton("Stop", on_click=stop_scan), status]),
            progress,
            summary,
        ],
        spacing=SPACING,
    )
    results_panel = card(
        ft.Column(
            [
                ft.Row([search, ft.OutlinedButton("CSV", on_click=lambda _: export_report("csv")), ft.OutlinedButton("JSON", on_click=lambda _: export_report("json")), ft.OutlinedButton("HTML", on_click=lambda _: export_report("html"))]),
                table,
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
    )
    history_panel = card(ft.Column([ft.OutlinedButton("Refresh", on_click=refresh_history), history_table], scroll=ft.ScrollMode.AUTO, expand=True))
    page.add(
        ft.Column(
            [
                heading("ScannerPort", 34),
                muted("Soft blue Flet UI. Same scanner engine, cleaner visual rhythm."),
                ft.Tabs(
                    length=3,
                    expand=True,
                    content=ft.Column(
                        [
                            ft.TabBar(tabs=[ft.Tab(label="Scan"), ft.Tab(label="Results"), ft.Tab(label="History")]),
                            ft.TabBarView(expand=True, controls=[scan_panel, results_panel, history_panel]),
                        ],
                        expand=True,
                    ),
                ),
            ],
            spacing=SPACING,
            expand=True,
        )
    )
