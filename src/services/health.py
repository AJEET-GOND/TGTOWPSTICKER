"""
Lightweight HTTP health check server for PaaS platforms (e.g. Koyeb Web Services).

Koyeb Web Services expect a process listening on $PORT (default 8000) that responds
with HTTP 200 to health check requests. This server runs inside the bot's asyncio
event loop with zero extra dependencies.
"""

import asyncio
import json
import logging
import os
from typing import Any, Callable, Dict, Optional

logger = logging.getLogger(__name__)


class HealthServer:
    def __init__(
        self,
        port: Optional[int] = None,
        status_provider: Optional[Callable[[], Dict[str, Any]]] = None,
        host: str = "0.0.0.0",
    ):
        self.host = host
        self.port = port if port is not None else int(os.getenv("PORT", "8000"))
        self.status_provider = status_provider or (lambda: {"status": "ok"})
        self._server: Optional[asyncio.AbstractServer] = None

    async def _handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ):
        try:
            request_line = await asyncio.wait_for(reader.readline(), timeout=5.0)
            if not request_line:
                return

            # Drain remaining headers so the client doesn't see a reset connection.
            while True:
                line = await asyncio.wait_for(reader.readline(), timeout=5.0)
                if not line or line in (b"\r\n", b"\n"):
                    break

            parts = request_line.decode("latin-1", errors="replace").split()
            method = parts[0].upper() if len(parts) >= 1 else "GET"
            path = parts[1].split("?", 1)[0] if len(parts) >= 2 else "/"

            if method not in ("GET", "HEAD"):
                body = json.dumps({"error": "Method Not Allowed"}).encode("utf-8")
                status_line = "405 Method Not Allowed"
            elif path in ("/", "/health", "/healthz", "/ready"):
                payload = self.status_provider()
                body = json.dumps(payload).encode("utf-8")
                status_line = "200 OK"
            else:
                body = json.dumps({"error": "Not Found"}).encode("utf-8")
                status_line = "404 Not Found"

            headers = (
                f"HTTP/1.1 {status_line}\r\n"
                "Content-Type: application/json\r\n"
                f"Content-Length: {len(body)}\r\n"
                "Connection: close\r\n"
                "\r\n"
            ).encode("latin-1")

            writer.write(headers)
            if method != "HEAD":
                writer.write(body)
            await writer.drain()
        except (asyncio.TimeoutError, ConnectionError, OSError):
            pass
        except Exception as e:
            logger.debug(f"Health server request error: {e}")
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass

    async def start(self):
        self._server = await asyncio.start_server(
            self._handle_client, self.host, self.port
        )
        logger.info(f"Health check server listening on http://{self.host}:{self.port}")

    async def stop(self):
        if self._server:
            self._server.close()
            try:
                await self._server.wait_closed()
            except Exception:
                pass
            self._server = None
            logger.info("Health check server stopped.")
