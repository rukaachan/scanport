PRESETS = {
    "Common": [20, 21, 22, 23, 25, 53, 80, 110, 143, 443, 587, 993, 995, 3306, 3389, 5432, 8080],
    "Web": [80, 443, 8000, 8080, 8443],
    "Remote": [22, 23, 3389, 5900],
    "Database": [1433, 1521, 3306, 5432, 6379, 27017],
    "Mail": [25, 110, 143, 465, 587, 993, 995],
}


def validate_port_range(start: str, end: str) -> range:
    try:
        first, last = int(start), int(end)
    except ValueError as exc:
        raise ValueError("Ports must be numbers") from exc
    if first < 1 or last > 65535 or first > last:
        raise ValueError("Use port range 1-65535, start <= end")
    return range(first, last + 1)


def parse_ports(text: str) -> list[int]:
    ports = set()
    for part in [item.strip() for item in text.split(",") if item.strip()]:
        if "-" in part:
            first, last = part.split("-", 1)
            ports.update(validate_port_range(first, last))
        else:
            ports.update(validate_port_range(part, part))
    return sorted(ports)
