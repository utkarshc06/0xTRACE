"""Render-only synthetic service. No live launcher or credential UI."""
from contextlib import contextmanager
import asyncio
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def settings(env, root):
    host = env.get("RENDER_EXTERNAL_HOSTNAME", "")
    port = env.get("PORT", "10000")
    if (env.get("TRACE_HOSTED_DEMO") != "1" or
            not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.onrender\.com", host) or
            not re.fullmatch(r"[1-9][0-9]{0,4}", port) or int(port) > 65535):
        raise ValueError("Invalid hosted demo configuration")
    if (any(k.upper().startswith(("SOC_", "SPLUNK_", "OLLAMA_", "GEMINI_", "UVICORN_"))
            or k.upper() == "DATABASE_URL" for k in env)
            or any(next(root.glob(pattern), None) for pattern in
                   ("lab.local.toml", ".env", ".env.*", "*.pem", "*.sqlite*", "*.db", "*.key"))):
        raise ValueError("Private settings or runtime files are forbidden")
    return host, int(port)


def deny_connections(event, args):
    # Process-local defense in depth. No outbound connections, including loopback.
    if event in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname",
                 "socket.gethostbyaddr", "socket.sendto", "subprocess.Popen", "os.system"}:
        raise PermissionError("Hosted demo network and process access disabled")


@contextmanager
def service():
    host, port = settings(os.environ, ROOT)
    from .demo import demo_app
    with demo_app(hosted_host=host) as app:
        yield app, port


def main():
    if len(sys.argv) != 1:
        raise SystemExit("Hosted mode takes no arguments")
    if not (ROOT / "frontend/dist/index.html").is_file():
        raise SystemExit("Build the dashboard first")
    import uvicorn
    settings(os.environ, ROOT)
    asyncio.run(serve(uvicorn))


async def serve(uvicorn):
    # Windows builds its event loop with a socket pair before this point.
    sys.addaudithook(deny_connections)
    with service() as (app, port):
        config = uvicorn.Config(app, host="0.0.0.0", port=port, proxy_headers=False,
                    loop="asyncio", workers=1, ws="none", access_log=False,
                    limit_concurrency=64, server_header=False)
        await uvicorn.Server(config).serve()


if __name__ == "__main__":
    main()
