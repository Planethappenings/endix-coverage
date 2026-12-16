# {"steam":[{"id":"bf6","q":"Battlefield 6","appid":optional,"pick":"trailer word"}], "videos":{"creators/x.mp4":"https://..."}, "seconds":75}
import json, os, re, subprocess, sys, requests
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT + "/trailers", exist_ok=True); os.makedirs(OUT + "/creators", exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}
T = str(spec.get("seconds", 75)); report = {}
def enc(src, out, vf, start="0"):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-user_agent", UA["User-Agent"], "-ss", start, "-i", src, "-t", T, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", out]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    return r.returncode, r.stderr[-300:]
for g in spec.get("steam", []):
    rep = report.setdefault(g["id"], {})
    try:
        appid = g.get("appid")
        if not appid:
            items = requests.get("https://store.steampowered.com/api/storesearch/", params={"term": g["q"], "l": "english", "cc": "US"}, headers=UA, timeout=20).json().get("items", [])
            rep["search"] = [[i["id"], i["name"]] for i in items[:5]]
            if not items: continue
            appid = items[0]["id"]
        d = requests.get("https://store.steampowered.com/api/appdetails", params={"appids": appid, "cc": "US", "l": "english"}, headers=UA, timeout=20).json()[str(appid)]
        movies = (d.get("data") or {}).get("movies") or []
        rep["appid"] = appid; rep["name"] = (d.get("data") or {}).get("name"); rep["movies"] = [m.get("name") for m in movies][:8]
        pick = g.get("pick", "")
        m = next((m for m in movies if pick and pick.lower() in (m.get("name") or "").lower()), movies[0] if movies else None)
        if not m: continue
        src = (m.get("mp4") or {}).get("max") or (m.get("webm") or {}).get("max") or m.get("hls_h264") or m.get("dash_h264") or (m.get("mp4") or {}).get("480")
        rep["movie"] = m.get("name"); rep["src"] = src
        rep["ffmpeg"] = enc(src, f"{OUT}/trailers/{g['id']}.mp4", "scale=1600:-2", g.get("start", "0"))
    except Exception as ex:
        rep["error"] = str(ex)
for path, url in spec.get("videos", {}).items():
    rep = report.setdefault(path, {})
    try: rep["ffmpeg"] = enc(url, f"{OUT}/{path}", "scale=720:-2")
    except Exception as ex: rep["error"] = str(ex)
json.dump(report, open(f"{OUT}/report-{os.path.basename(sys.argv[1])}", "w"), indent=1)
print(json.dumps(report, indent=1)[:6000])
