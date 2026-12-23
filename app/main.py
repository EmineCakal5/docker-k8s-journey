import hashlib
import json
import os
import pathlib
import socket
import time
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

app = FastAPI(title="URL Shortener", version="1.0.0")

STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "file").lower()
DATA_FILE = pathlib.Path(os.getenv("DATA_FILE", "/data/urls.json"))
REDIS_URL = os.getenv("REDIS_URL", "")
HOSTNAME = socket.gethostname()


class ShortenRequest(BaseModel):
    url: HttpUrl
    custom_code: Optional[str] = None


def _read_secret(env_key: str, file_env_key: str, default: str = "") -> str:
    secret_file = os.getenv(file_env_key)
    if secret_file and pathlib.Path(secret_file).exists():
        return pathlib.Path(secret_file).read_text(encoding="utf-8").strip()
    return os.getenv(env_key, default)


def _get_database_url() -> str:
    direct = os.getenv("DATABASE_URL")
    if direct:
        return direct
    user = os.getenv("POSTGRES_USER", "shortener")
    password = _read_secret("POSTGRES_PASSWORD", "POSTGRES_PASSWORD_FILE", "shortener")
    host = os.getenv("POSTGRES_HOST", "postgres")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "shortener")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def _make_code(url: str, custom_code: Optional[str] = None) -> str:
    if custom_code:
        return custom_code.strip()
    digest = hashlib.sha256(f"{url}-{time.time_ns()}".encode("utf-8")).hexdigest()
    return digest[:7]


def _get_redis():
    if not REDIS_URL:
        return None
    import redis

    return redis.from_url(REDIS_URL, decode_responses=True)


def _load_file_store() -> dict:
    if not DATA_FILE.exists():
        return {}
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def _save_file_store(data: dict) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _init_postgres() -> None:
    import psycopg

    with psycopg.connect(_get_database_url(), autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS urls (
                    code VARCHAR(64) PRIMARY KEY,
                    target_url TEXT NOT NULL,
                    hits INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )


@app.on_event("startup")
def on_startup() -> None:
    if STORAGE_BACKEND == "postgres":
        _init_postgres()
    else:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        if not DATA_FILE.exists():
            _save_file_store({})


@app.get("/")
def root():
    return {
        "service": "url-shortener",
        "backend": STORAGE_BACKEND,
        "pod_or_container": HOSTNAME,
    }


@app.get("/health")
def health():
    status = {"status": "ok", "backend": STORAGE_BACKEND, "host": HOSTNAME}
    if STORAGE_BACKEND == "postgres":
        import psycopg

        try:
            with psycopg.connect(_get_database_url(), connect_timeout=2) as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1;")
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"postgres error: {exc}")

    r = _get_redis()
    if r is not None:
        try:
            r.ping()
            status["redis"] = "ok"
        except Exception as exc:
            status["redis"] = f"error: {exc}"
    return status


@app.post("/shorten", status_code=201)
def shorten_url(payload: ShortenRequest):
    url_str = str(payload.url)
    code = _make_code(url_str, payload.custom_code)

    if STORAGE_BACKEND == "postgres":
        import psycopg

        with psycopg.connect(_get_database_url(), autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO urls (code, target_url) VALUES (%s, %s) ON CONFLICT (code) DO NOTHING;",
                    (code, url_str),
                )
                if cur.rowcount == 0:
                    raise HTTPException(status_code=409, detail="Bu kod zaten kullanımda.")
    else:
        store = _load_file_store()
        if code in store:
            raise HTTPException(status_code=409, detail="Bu kod zaten kullanımda.")
        store[code] = {"url": url_str, "hits": 0}
        _save_file_store(store)

    r = _get_redis()
    if r is not None:
        try:
            r.setex(f"url:{code}", 3600, url_str)
        except Exception:
            pass

    return {"code": code, "url": url_str, "served_by": HOSTNAME}


@app.get("/stats/{code}")
def stats(code: str):
    if STORAGE_BACKEND == "postgres":
        import psycopg

        with psycopg.connect(_get_database_url()) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT target_url, hits, created_at FROM urls WHERE code = %s;", (code,))
                row = cur.fetchone()
                if not row:
                    raise HTTPException(status_code=404, detail="Kod bulunamadı.")
                return {
                    "code": code,
                    "url": row[0],
                    "hits": row[1],
                    "created_at": row[2].isoformat(),
                }

    store = _load_file_store()
    entry = store.get(code)
    if not entry:
        raise HTTPException(status_code=404, detail="Kod bulunamadı.")
    return {"code": code, "url": entry["url"], "hits": entry["hits"]}


@app.get("/r/{code}")
def redirect_url(code: str):
    target_url = None
    r = _get_redis()
    if r is not None:
        try:
            target_url = r.get(f"url:{code}")
        except Exception:
            target_url = None

    if STORAGE_BACKEND == "postgres":
        import psycopg

        with psycopg.connect(_get_database_url(), autocommit=True) as conn:
            with conn.cursor() as cur:
                if target_url:
                    cur.execute("UPDATE urls SET hits = hits + 1 WHERE code = %s;", (code,))
                else:
                    cur.execute(
                        "UPDATE urls SET hits = hits + 1 WHERE code = %s RETURNING target_url;",
                        (code,),
                    )
                    row = cur.fetchone()
                    if not row:
                        raise HTTPException(status_code=404, detail="Kod bulunamadı.")
                    target_url = row[0]
                    if r is not None:
                        try:
                            r.setex(f"url:{code}", 3600, target_url)
                        except Exception:
                            pass
    else:
        store = _load_file_store()
        if code not in store:
            raise HTTPException(status_code=404, detail="Kod bulunamadı.")
        store[code]["hits"] += 1
        target_url = store[code]["url"]
        _save_file_store(store)

    return RedirectResponse(url=target_url, status_code=307)
