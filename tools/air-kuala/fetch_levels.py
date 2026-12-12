#!/usr/bin/env python3
"""Air Kuala: read live river levels from JPS Public InfoBanjir and write levels.json.

  python3 fetch_levels.py          fetch once
  python3 fetch_levels.py --serve  fetch every 5 min and serve this folder on http://localhost:8000

JPS updates its stations every 15 minutes. There is no official API; this reads the public
water-level table for Kuala Lumpur (state=WLH), so check it still works before each show.
"""
import html, json, re, sys, threading, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://publicinfobanjir.water.gov.my/aras-air/data-paras-air/aras-air-data/?state=WLH&district=ALL&station=ALL&lang=en"
HERE = Path(__file__).resolve().parent
# Stations just above and just below the Klang-Gombak confluence (Masjid Jamek).
STATIONS = {
    "klang": "3116435",       # Sg. Klang di Jambatan Tun Perak
    "gombak": "3116439",      # Sg. Gombak di Jln. Parlimen
    "confluence": "3116436",  # Sg. Klang di Leboh Pasar (below the meeting point)
}

def num(x):
    try: return float(x)
    except ValueError: return None

def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (Air Kuala artwork)"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    rows = {}
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        c = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
        if len(c) >= 12: rows[c[1]] = c
    out = {"source": "JPS Public InfoBanjir", "fetched": datetime.now(timezone.utc).isoformat(timespec="seconds"), "stations": {}}
    for key, sid in STATIONS.items():
        c = rows.get(sid)
        if not c: continue
        out["stations"][key] = {"id": sid, "name": c[2], "updated": c[6], "level": num(c[7]),
                                "normal": num(c[8]), "alert": num(c[9]), "warning": num(c[10]), "danger": num(c[11])}
    if len(out["stations"]) < 3: raise RuntimeError("station rows not found; the JPS page may have changed")
    tmp = HERE / "levels.json.tmp"
    tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    tmp.replace(HERE / "levels.json")
    return out

def loop():
    while True:
        try:
            o = fetch(); print(time.strftime("%H:%M"), {k: v["level"] for k, v in o["stations"].items()}, flush=True)
        except Exception as e:
            print("fetch failed, keeping last levels.json:", e, flush=True)
        time.sleep(300)

if __name__ == "__main__":
    if "--serve" in sys.argv:
        import functools, http.server
        threading.Thread(target=loop, daemon=True).start()
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(HERE))
        print("Air Kuala on http://localhost:8000"); http.server.ThreadingHTTPServer(("", 8000), h).serve_forever()
    else:
        print(json.dumps(fetch(), indent=1, ensure_ascii=False))
