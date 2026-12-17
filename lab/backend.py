"""Loopback console with viewer defaults and one optional operator drill."""
import argparse
import getpass
import os
from typing import Literal
from pydantic import BaseModel, ConfigDict
from pathlib import Path

from fastapi import APIRouter, FastAPI, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
import uvicorn

from history import History
from control import Drill
from diagnosis import Rules
from automation import backup_records

CONSOLE = Path(__file__).resolve().parents[1]/"frontend"/"dist"


class Confirmation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirm: Literal["ship-wan-a-drill"]


def create_app(history, operator=None, diagnosis=None):
    service = APIRouter()
    control = Drill(operator)
    rules = diagnosis or Rules()
    api = FastAPI(title="OceanGrid network status", version="1.0", docs_url=None, redoc_url=None)
    api.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    if (CONSOLE/"index.html").is_file() and (CONSOLE/"assets").is_dir():
        api.mount("/assets", StaticFiles(directory=CONSOLE/"assets"), name="assets")

        @api.get("/", include_in_schema=False)
        def console():
            return FileResponse(CONSOLE/"index.html")

    @api.middleware("http")
    async def no_cache(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = ("public, max-age=31536000, immutable"
                                             if request.url.path.startswith("/assets/")
                                             and response.status_code == 200 else "no-store")
        return response

    @api.get("/healthz")
    def healthz():
        history.runs(1)
        return {"service": "oceangrid", "storage": "ok"}

    @api.get("/readyz")
    def readyz():
        state = history.status()
        ready = state["health"] == "healthy"
        return JSONResponse({"ready": ready, "health": state["health"]}, 200 if ready else 503)

    @service.get("/status")
    def status():
        return history.status()

    @service.get("/devices")
    def devices():
        runs = history.runs(1)
        if not runs:
            return {"run_id": None, "devices": {}}
        last = runs[0]
        return {"run_id": last["id"], "state": last["state"],
                "devices": last["metadata"]["devices"], "verified_at": last["started"]}

    @service.get("/runs")
    def runs(limit: int = Query(10, ge=1, le=50)):
        return history.runs(limit)

    @service.get("/telemetry")
    def telemetry(limit: int = Query(30, ge=1, le=200), run_id: int | None = Query(None, ge=1)):
        return history.samples(limit, run_id)

    @service.get("/incidents")
    def incidents(limit: int = Query(30, ge=1, le=200), run_id: int | None = Query(None, ge=1)):
        return history.incidents(limit, run_id)

    @service.get("/diagnoses")
    def diagnoses(limit: int = Query(20, ge=1, le=100)):
        events = history.incidents(limit)
        groups = {}
        for row in history.samples(2000):
            groups.setdefault(row["run_id"], []).append(row)
        return [rules.explain(event, groups.get(event["run_id"], [])) for event in events]

    @service.get("/backups")
    def backups():
        return backup_records()

    api.include_router(service, prefix="/api/v1")
    api.include_router(service, prefix="/api", include_in_schema=False)

    @api.get("/api/v1/drills")
    def drill_status():
        return control.status()

    @api.post("/api/v1/drills", status_code=202)
    def drill(request: Request, confirmation: Confirmation):
        return control.start(request)

    return api


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=int(os.getenv("OCEANGRID_PORT", "8766")))
    parser.add_argument("--operator", action="store_true", help="authorize one local drill")
    args = parser.parse_args()
    phrase = None
    if args.operator:
        import sys
        if not sys.stdin.isatty():
            parser.error("Use an interactive Ubuntu terminal")
        phrase = getpass.getpass("New temporary drill passphrase (16+ ASCII characters): ")
        if len(phrase) < 16 or not phrase.isascii() or not phrase.isprintable() or phrase != phrase.strip():
            parser.error("Use 16+ printable ASCII characters without surrounding whitespace")
    app = create_app(History(), phrase)
    del phrase
    uvicorn.run(app, host="127.0.0.1", port=args.port, access_log=False)
