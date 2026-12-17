"""One-shot, explicitly enabled local operator capability. Never accept shell or device input."""
from hashlib import sha256
import logging
import secrets
import subprocess
import sys
from threading import Lock

from fastapi import HTTPException
from model import ROOT
from og import call

log = logging.getLogger("uvicorn.error")


class Drill:
    def __init__(self, phrase=None):
        self._digest = sha256(phrase.encode()).digest() if phrase else None
        self._lock = Lock()
        self._job = None

    def status(self):
        rc = self._job.poll() if self._job else None
        return {"enabled": self._digest is not None,
                "state": ("idle" if self._job is None else "running" if rc is None else
                          "complete" if rc == 0 else "failed")}

    def start(self, request):
        with self._lock:
            if self._digest is None:
                raise HTTPException(403, "Operator control is disabled or already used")
            origin = request.headers.get("origin")
            if origin and origin != "http://"+request.headers["host"]:
                raise HTTPException(403, "Use the local console origin")
            auth = request.headers.get("authorization", "")
            if not auth.startswith("Bearer ") or not secrets.compare_digest(
                    sha256(auth[7:].encode()).digest(), self._digest):
                raise HTTPException(401, "Operator authorization required")
            try:
                if any(call("docker", "ps", "-aq", "--filter", "name=^/"+prefix)
                       for prefix in ("clab-og", "ogmon-")):
                    raise HTTPException(409, "An OceanGrid deployment already exists")
                self._job = subprocess.Popen([sys.executable, str(ROOT/"lab/collect.py"), "--drill"],
                                             cwd=ROOT, stdin=subprocess.DEVNULL, start_new_session=True)
            except (OSError, RuntimeError, subprocess.TimeoutExpired):
                raise HTTPException(503, "Cannot start the isolated drill") from None
            self._digest = None
            log.info("operator action=wan-drill status=accepted")
            return self.status()
