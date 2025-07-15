"""
Full smoke-test for ORo-Telemetry backend.
▪ Requires: running Postgres with empty 'telemetry' DB, virtual-env activated,
  `psycopg2-binary` installed.
▪ What it does:
   1. Launches uvicorn in a background thread.
   2. Creates 1 device + 1 metric type.
   3. Pushes two telemetry samples.
   4. Asserts history + summary values.
   5. Connects to WebSocket, receives at least one frame, checks latest value.
   6. Prints green PASS or raises AssertionError.
"""

import asyncio, json, os, signal, subprocess, sys, time, uuid
from datetime import datetime

import requests
import websockets

BASE = "http://127.0.0.1:8000"

def _wait_server(timeout=15):
    for _ in range(timeout * 10):
        try:
            if requests.get(f"{BASE}/docs").status_code == 200:
                return
        except requests.ConnectionError:
            pass
        time.sleep(0.1)
    raise RuntimeError("Uvicorn did not start in time.")

async def _ws_check(dev_id: uuid.UUID, expect_last: str):
    url = f"ws://127.0.0.1:8000/ws/telemetry/{dev_id}"
    async with websockets.connect(url, ping_interval=None) as ws:
        frame = json.loads(await ws.recv())       # first snapshot
        latest = frame[0]["value"]
        assert latest == expect_last, f"WS latest={latest}, expected {expect_last}"

def main():
    # 1. start server --------------------------------------------------
    uvicorn = subprocess.Popen(
        ["uvicorn", "backend.app.main:app", "--env-file", ".env"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        _wait_server()

        # 2. register device & metric ---------------------------------
        dev_res = requests.post(f"{BASE}/devices/", json={
            "device_name": "SmokeBot",
            "model": "Alpha"
        }).json()
        dev_id = dev_res["device_id"]

        met_res = requests.post(f"{BASE}/metrics/types/", json={
            "metric_name": "battery",
            "metric_unit": "%"
        }).json()
        met_id = met_res["metric_id"]

        # 3. push two samples -----------------------------------------
        for val in ("95", "87"):
            requests.post(f"{BASE}/metrics/{dev_id}/data/", json={
                "metric_id": met_id,
                "value": val
            }).raise_for_status()

        # 4. history check --------------------------------------------
        hist = requests.get(
            f"{BASE}/metrics/{dev_id}/data/?limit=2"
        ).json()
        assert len(hist) == 2 and hist[0]["value"] == "87", "history wrong order"

        # 5. summary check --------------------------------------------
        summ = requests.get(f"{BASE}/metrics/{dev_id}/summary/").json()[0]
        assert int(summ["min"]) == 87 and int(summ["max"]) == 95, "summary agg"
        assert int(round(float(summ["avg"]))) == 91, "summary avg"

        # 6. websocket check ------------------------------------------
        asyncio.run(_ws_check(dev_id, expect_last="87"))

        print("\n✅  ALL TESTS PASSED\n")

    finally:
        # graceful shutdown
        if uvicorn.poll() is None:
            os.kill(uvicorn.pid, signal.SIGTERM)
            uvicorn.wait()

if __name__ == "__main__":
    main()
