import argparse
import shutil
import subprocess
import sys
from pathlib import Path

MAX_LINES = 250
ROOT = Path(__file__).parent


def run(name: str, command: list[str]) -> bool:
    print(f"\n== {name} ==")
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode:
        print(f"{name} failed with exit code {result.returncode}")
        return False
    return True


def check_line_limit() -> bool:
    print(f"\n== file line limit <= {MAX_LINES} ==")
    ok = True
    for path in sorted(ROOT.rglob("*.py")):
        if "__pycache__" in path.parts or ".ruff_cache" in path.parts or "flet" in path.parts:
            continue
        lines = len(path.read_text(encoding="utf-8").splitlines())
        print(f"{lines:>3}  {path.relative_to(ROOT)}")
        if lines > MAX_LINES:
            ok = False
    if not ok:
        print(f"Some files exceed {MAX_LINES} lines")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Run ScannerPort preflight checks.")
    parser.add_argument("--jscpd", action="store_true", help="also run duplicate-code scan through npx jscpd")
    args = parser.parse_args()

    compile_files = ["app.py", "flet_app.py", "scanner.py"]
    compile_files += [str(path) for path in (ROOT / "scannerport").glob("*.py")]
    compile_files += [str(path) for path in (ROOT / "scannerport_flet").glob("*.py")]
    check_paths = ["app.py", "check.py", "flet_app.py", "scanner.py", "scannerport", "scannerport_flet", "tests"]
    checks = [
        check_line_limit(),
        run("ruff", [sys.executable, "-m", "ruff", "check", *check_paths]),
        run("ty", [sys.executable, "-m", "ty", "check", *check_paths]),
        run("tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
        run("compile", [sys.executable, "-m", "py_compile", *compile_files]),
    ]
    if args.jscpd:
        npx = shutil.which("npx") or shutil.which("npx.cmd")
        if not npx:
            print("\n== jscpd ==\nnpx not found")
            checks.append(False)
        else:
            checks.append(run("jscpd", [npx, "--yes", "jscpd", "--reporters", "ai", "--ignore", "**/__pycache__/**,**/.venv/**,flet/**", "."]))
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
