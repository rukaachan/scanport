from datetime import datetime

STATUS_COLORS = {"Open": "#2F7D5C", "Closed": "#B85A5A"}
RISK_COLORS = {
    "Database exposed": "#9A6A2F",
    "High risk plaintext": "#B85A5A",
    "Remote admin": "#2F5F9F",
    "Remote desktop": "#2F5F9F",
}


def scan_status_text(target: str, ip: str) -> str:
    return f"Scanning {target} ({ip})"


def export_filename(kind: str, now: datetime | None = None) -> str:
    timestamp = (now or datetime.now()).strftime("%Y-%m-%d_%H%M")
    return f"scannerport_{timestamp}.{kind}"


def status_color(status: str) -> str:
    return STATUS_COLORS.get(status, "#9A6A2F")


def risk_color(risk: str) -> str:
    return RISK_COLORS.get(risk, "#526173")
