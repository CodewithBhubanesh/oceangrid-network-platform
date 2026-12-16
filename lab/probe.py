"""Runs inside a segmented test endpoint. Only fixed lab addresses are probed."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
import os
import subprocess

site = os.environ["SITE"]
tags = os.environ["ZONES"].split()
remote = "100" if site == "1" else "1"


def probe(pair):
    version, src, dst = pair
    addr = (f"10.{site}.{dst}.1" if version == 4 else f"fd71:6f67:{site}:{dst}::1")
    if dst == "remote":
        addr = f"10.{remote}.50.10"
    cmd = ["ping" if version == 4 else "ping6", "-I", "eth1."+src, "-c", "1", "-W", "1", addr]
    p = subprocess.run(cmd, timeout=5, text=True, capture_output=True)
    if "1 packets transmitted" not in p.stdout or p.returncode not in (0, 1):
        raise RuntimeError(f"probe error {pair}: {p.stderr[:120]}")
    return f"v{version}/{src}/{dst}", int("1 packets received" in p.stdout)


pairs = list(product([4, 6], tags, tags)) + [(4, tag, "remote") for tag in tags]
with ThreadPoolExecutor(max_workers=10) as pool:
    print(json.dumps(dict(pool.map(probe, pairs))))
