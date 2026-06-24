from .core import PortScanResult
from .risk import risk_label


def filter_results(results: list[PortScanResult], open_only=False) -> list[PortScanResult]:
    return [result for result in results if result.status == "Open"] if open_only else list(results)

def search_results(results: list[PortScanResult], query: str) -> list[PortScanResult]:
    term = query.lower().strip()
    if not term:
        return list(results)
    return [
        result for result in results
        if term in f"{result.port} {result.service} {result.status} {result.banner}".lower()
    ]

def sort_results(results: list[PortScanResult], field: str, reverse=False) -> list[PortScanResult]:
    keys = {
        "port": lambda result: result.port,
        "service": lambda result: result.service,
        "status": lambda result: result.status,
        "banner": lambda result: result.banner,
        "risk": lambda result: risk_label(result.port)[0],
    }
    return sorted(results, key=keys.get(field, keys["port"]), reverse=reverse)


def summarize_results(results: list[PortScanResult], duration: float) -> str:
    counts = {status: sum(1 for result in results if result.status == status) for status in ("Open", "Closed", "Error")}
    return f"Total: {len(results)} | Open: {counts['Open']} | Closed: {counts['Closed']} | Error: {counts['Error']} | Time: {duration:.2f}s"
