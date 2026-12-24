"""Reproducible hosted frontend build from the repository root."""
import os
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    os.chdir(root)
    if sys.version_info[:3] != (3, 15, 1):
        raise SystemExit("Expected Python 3.15.1")
    if subprocess.check_output(["node", "--version"], text=True).strip() != "v24.22.1":
        raise SystemExit("Expected Node 24.22.1")
    if (any(key.upper().startswith(("VITE_", "SPLUNK_", "SOC_", "GEMINI_", "OLLAMA_"))
            for key in os.environ) or any(Path("frontend").glob(".env*"))):
        raise SystemExit("Use a clean hosted build environment")
    npm = "npm.cmd" if os.name == "nt" else "npm"
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    subprocess.run([sys.executable, "-m", "pip", "check"], check=True)
    subprocess.run([npm, "--prefix", "frontend", "ci", "--include=dev", "--no-audit"], check=True)
    subprocess.run([npm, "--prefix", "frontend", "run", "build"], check=True)
    if not Path("frontend/dist/index.html").is_file():
        raise SystemExit("Missing dashboard")


if __name__ == "__main__":
    main()
