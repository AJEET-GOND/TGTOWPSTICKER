
import ssl as ssl_module
import asyncpg
from typing import Optional
from src.core.config import (
    DB_NAME,
    DB_USER,
    DB_PASSWORD,
    DB_HOST,
    DB_PORT,
    DB_SSLMODE,
    DB_POOL_MIN_SIZE,
    DB_POOL_MAX_SIZE,
)

_pool: Optional[asyncpg.Pool] = None


def _resolve_ssl_param():
    """Map PostgreSQL sslmode values to asyncpg's ssl parameter."""
    if not DB_SSLMODE:
        return None
    mode = DB_SSLMODE.lower()
    if mode == "disable":
        return False
    if mode in ("allow", "prefer"):
        return "prefer"
    if mode == "require":
        # Managed Postgres (e.g. Koyeb/Neon) may use certificates requiring
        # TLS without strict hostname/CA verification in slim containers.
        ctx = ssl_module.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl_module.CERT_NONE
        return ctx
    if mode in ("verify-ca", "verify-full"):
        ctx = ssl_module.create_default_context()
        ctx.check_hostname = mode == "verify-full"
        return ctx
    return None


async def init_pool():
    """Initializes the database connection pool."""
    global _pool
    try:
        pool_kwargs = dict(
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            host=DB_HOST,
            port=DB_PORT,
            min_size=DB_POOL_MIN_SIZE,
            max_size=DB_POOL_MAX_SIZE,
            command_timeout=10,
            statement_cache_size=1000,
            max_inactive_connection_lifetime=300,
        )
        ssl_param = _resolve_ssl_param()
        if ssl_param is not None:
            pool_kwargs["ssl"] = ssl_param
        _pool = await asyncpg.create_pool(**pool_kwargs)
        return _pool
    except Exception as e:
        raise RuntimeError(f"Could not create DB pool. Exception: {e}")

async def close_pool():
    """Closes the database connection pool."""
    global _pool
    if _pool:
        await _pool.close()
        _pool = None

def get_pool() -> asyncpg.Pool:
    """Returns the database connection pool."""
    global _pool
    if _pool:
        return _pool
    raise RuntimeError("Could not get DB pool!")

