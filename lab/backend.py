"""Read-only loopback API. All Docker operations stay in a separate collector."""
import argparse
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
import uvicorn

from history import History

CONSOLE = Path(__file__).resolve().parents[1]/"frontend"/"dist"


def create_app(history):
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

    @api.get("/api/status")
    def status():
        return history.status()

    @api.get("/api/devices")
    def devices():
        runs = history.runs(1)
        if not runs:
            return {"run_id": None, "devices": {}}
        last = runs[0]
        return {"run_id": last["id"], "state": last["state"],
                "devices": last["metadata"]["devices"], "verified_at": last["started"]}

    @api.get("/api/runs")
    def runs(limit: int = Query(10, ge=1, le=50)):
        return history.runs(limit)

    @api.get("/api/telemetry")
    def telemetry(limit: int = Query(30, ge=1, le=200), run_id: int | None = Query(None, ge=1)):
        return history.samples(limit, run_id)

    @api.get("/api/incidents")
    def incidents(limit: int = Query(30, ge=1, le=200), run_id: int | None = Query(None, ge=1)):
        return history.incidents(limit, run_id)

    return api


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    uvicorn.run(create_app(History()), host="127.0.0.1", port=args.port, access_log=False)
