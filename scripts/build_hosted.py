"""Build the hosted bundle with a private, checksum-pinned Node toolchain."""
import hashlib
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import zipfile


NODE = "24.22.1"
# Official https://nodejs.org/dist/v24.22.1/SHASUMS256.txt
ARCHIVES = {
    "linux": ("linux-x64", ".tar.xz", "6c172a9ab6718f7b801fb5a7bd486af2ee5e32758086a04b84fcce2aa77095e6"),
    "win32": ("win-x64", ".zip", "d2046d28c2c3dcd211ac5145c0bf30e2047ef9dfb306693c8c6e2eccd8b95fa5"),
}


def version(command):
    """Never print arbitrary subprocess output or environment values."""
    try:
        value = subprocess.check_output(
            [*command, "--version"], stderr=subprocess.DEVNULL, timeout=15
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return "unavailable"
    if not re.fullmatch(rb"v?[0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,4}", value):
        return "unknown"
    return value.decode("ascii")


def install_node(folder):
    if sys.platform not in ARCHIVES or platform.machine().lower() not in {"amd64", "x86_64"}:
        raise SystemExit("Hosted builds require Linux x64 or Windows x64")
    target, extension, digest = ARCHIVES[sys.platform]
    name = f"node-v{NODE}-{target}"
    archive = folder / (name + extension)
    with urlopen(f"https://nodejs.org/dist/v{NODE}/{archive.name}", timeout=90) as response:
        with archive.open("xb") as out:
            shutil.copyfileobj(response, out)
    with archive.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != digest:
            raise SystemExit("Node archive failed SHA-256 verification")
    root = folder / name
    if sys.platform == "win32":
        with zipfile.ZipFile(archive) as package:
            package.extractall(folder)
        return root / "node.exe", root / "node_modules/npm/bin/npm-cli.js"
    with tarfile.open(archive, "r:xz") as package:
        package.extractall(folder, filter="data")
    return root / "bin/node", root / "lib/node_modules/npm/bin/npm-cli.js"


def main():
    os.chdir(Path(__file__).resolve().parents[1])
    if (any(key.upper().startswith(("VITE_", "SPLUNK_", "SOC_", "GEMINI_", "OLLAMA_"))
            for key in os.environ) or any(Path("frontend").glob(".env*"))):
        raise SystemExit("Use a clean hosted build environment")
    npm = "npm.cmd" if os.name == "nt" else "npm"
    print(f"System Python {platform.python_version()} | Node {version(['node'])} | npm {version([npm])}",
          flush=True)
    if sys.version_info[:3] != (3, 15, 1):
        raise SystemExit("Expected Python 3.15.1")
    with TemporaryDirectory(prefix="trace-build-") as tmp:
        node, cli = install_node(Path(tmp))
        node_version, npm_version = version([node]), version([node, cli])
        print(f"Build Node {node_version} | npm {npm_version}", flush=True)
        if node_version != "v" + NODE or not npm_version[0].isdigit():
            raise SystemExit("Invalid pinned Node or bundled npm")
        env = os.environ.copy()
        env["PATH"] = str(node.parent) + os.pathsep + env.get("PATH", "")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        subprocess.run([sys.executable, "-m", "pip", "check"], check=True)
        command = [node, cli, "--prefix", "frontend"]
        subprocess.run([*command, "ci", "--include=dev", "--no-audit"], check=True, env=env)
        subprocess.run([*command, "run", "build"], check=True, env=env)
    if not Path("frontend/dist/index.html").is_file():
        raise SystemExit("Missing dashboard")


if __name__ == "__main__":
    main()
