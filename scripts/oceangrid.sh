#!/usr/bin/env bash
# Ubuntu entrypoint. Keep this WSL client open while serving.
set -euo pipefail
cd "$(dirname "$0")/.."
api=${OCEANGRID_PYTHON:-"$HOME/.venvs/oceangrid-api/bin/python"}
port=${OCEANGRID_PORT:-8766}
[[ "$port" =~ ^[0-9]{1,5}$ ]] && (( port > 1023 && port < 65536 )) || {
  echo 'Use an unprivileged local port' >&2
  exit 2
}
case "${1:-help}" in
  build)
    cd frontend
    if [[ ! -x node_modules/.bin/vite ]]; then npm ci --ignore-scripts; fi
    npm run build
    ;;
  start|operator)
    [[ -x "$api" && -s frontend/dist/index.html ]] || {
      echo 'Check the API environment and run bash scripts/oceangrid.sh build' >&2
      exit 1
    }
    mkdir -p .run
    exec 8>".run/web-$port.lock"
    flock -n 8 || { echo "Console already active on $port"; exit 1; }
    args=()
    if [[ $1 == operator ]]; then args+=(--operator); fi
    echo "$$" > ".run/web-$port.pid"
    exec "$api" lab/backend.py --port "$port" "${args[@]}"
    ;;
  stop)
    # Refuse recycled PIDs, unrelated checkouts and arbitrary commands.
    python3 - "$port" <<'PY'
import os, signal, sys, time
from pathlib import Path
port=sys.argv[1]
marker=Path(".run")/f"web-{port}.pid"
if not marker.is_file():
    sys.exit("No managed server. Stop a manually launched server in its terminal.")
pid=int(marker.read_text())
proc=Path("/proc")/str(pid)
if not proc.exists():
    sys.exit(0)
args=(proc/"cmdline").read_bytes().decode().strip("\0").split("\0")
expected=["lab/backend.py", "--port", port]
if ((proc/"cwd").resolve()!=Path.cwd() or args[1:] not in (expected, expected+["--operator"])
        or not (proc/"exe").resolve().name.startswith("python")):
    sys.exit("Server identity differs. No signal sent.")
os.kill(pid,signal.SIGINT)
for _ in range(100):
    if not proc.exists() or (proc/"stat").read_text().split()[2]=="Z":
        print("Console stopped")
        break
    time.sleep(.1)
else:
    sys.exit("Shutdown pending. Check the server terminal.")
PY
    ;;
  watch|drill) exec "$api" lab/collect.py "--$1" ;;
  status)
    docker ps -a --filter name=^/clab-og --format '{{.Names}} {{.State}}'
    docker ps -a --filter name=^/ogmon- --format '{{.Names}} {{.State}}'
    curl --max-time 3 -fsS "http://127.0.0.1:$port/healthz" || echo 'Console offline'
    echo
    ;;
  test)
    "$api" -m unittest discover -s lab -p 'test_*.py'
    PYTHONPATH=lab "$api" -m unittest discover -s tests -p 'test_*.py'
    ;;
  *) echo 'Usage: bash scripts/oceangrid.sh build|start|operator|stop|watch|drill|status|test' ;;
esac
