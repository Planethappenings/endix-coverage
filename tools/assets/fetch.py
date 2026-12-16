# Fetches images described in a spec JSON:
# {"out": "summary-2026/raw", "logos": [{"id","wiki"?,"site"?,"urls"?}], "covers": [{"id","slugs":[...]}], "files": {"path": "url"}}
import json, os, re, sys, hashlib, requests
from urllib.parse import urljoin
from bs4 import BeautifulSoup
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}
spec = json.load(open(sys.argv[1]))
OUT = spec.get("out", "summary-2026/raw")
report = {}
def get(url, **kw):
    return requests.get(url, headers=UA, timeout=25, allow_redirects=True, **kw)
def ext_of(url, ctype):
    if "svg" in (ctype or "") or url.lower().split("?")[0].endswith(".svg"): return "svg"
    for e in ("png", "webp", "jpg", "jpeg", "gif", "ico", "avif"):
        if e in (ctype or "") or url.lower().split("?")[0].endswith("." + e): return "jpg" if e == "jpeg" else e
    return "bin"
def save(folder, name, url, rep):
    try:
        r = get(url)
        if r.status_code != 200 or len(r.content) < 80: rep.append(f"{name}: HTTP {r.status_code} {url}"); return None
        e = ext_of(url, r.headers.get("content-type", ""))
        os.makedirs(folder, exist_ok=True)
        p = f"{folder}/{name}.{e}"
        open(p, "wb").write(r.content); rep.append(f"{name}.{e}: {url}"); return p
    except Exception as ex:
        rep.append(f"{name}: error {ex} {url}")
for L in spec.get("logos", []):
    folder = f"{OUT}/logos/{L['id']}"; rep = report.setdefault(L["id"], [])
    if L.get("wiki"):
        try:
            j = get("https://en.wikipedia.org/w/api.php", params={"action": "query", "prop": "pageimages", "piprop": "original", "titles": L["wiki"], "format": "json", "redirects": 1}).json()
            for pg in j["query"]["pages"].values():
                src = (pg.get("original") or {}).get("source")
                if src: save(folder, "wiki", src, rep)
                else: rep.append("wiki: no page image")
        except Exception as ex: rep.append(f"wiki error {ex}")
    for i, u in enumerate(L.get("urls", [])): save(folder, f"url{i}", u, rep)
    if L.get("site"):
        try:
            r = get(L["site"]); base = r.url
            rep.append(f"site {r.status_code} {base}")
            soup = BeautifulSoup(r.text, "html.parser")
            n = 0
            for svg in soup.find_all("svg"):
                ctx = " ".join(str(x) for el in [svg] + list(svg.parents)[:3] for x in [el.get("class", ""), el.get("id", ""), el.get("aria-label", ""), el.get("href", "")] if x)
                if re.search(r"logo|brand|home", ctx, re.I) and len(str(svg)) > 300:
                    os.makedirs(folder, exist_ok=True)
                    s = str(svg)
                    if "xmlns" not in s: s = s.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
                    open(f"{folder}/inline{n}.svg", "w").write(s); rep.append(f"inline{n}.svg"); n += 1
                    if n >= 3: break
            k = 0
            for img in soup.find_all("img"):
                attrs = " ".join(str(img.get(a, "")) for a in ("src", "alt", "class", "id", "data-src"))
                par = " ".join(str(x) for el in list(img.parents)[:2] for x in [el.get("class", ""), el.get("id", ""), el.get("href", "")] if x)
                if re.search(r"logo", attrs + " " + par, re.I):
                    src = img.get("src") or img.get("data-src") or ""
                    if (not src or src.startswith("data:")) and img.get("srcset"): src = img["srcset"].split(",")[-1].strip().split(" ")[0]
                    if src and not src.startswith("data:"):
                        save(folder, f"img{k}", urljoin(base, src), rep); k += 1
                        if k >= 4: break
            for ln in soup.find_all("link"):
                rel = " ".join(ln.get("rel", [])).lower()
                if any(t in rel for t in ("apple-touch-icon", "mask-icon", "icon")) and ln.get("href"):
                    save(folder, "icon-" + re.sub(r"\W+", "", rel)[:20] + hashlib.md5(ln["href"].encode()).hexdigest()[:4], urljoin(base, ln["href"]), rep)
            og = soup.find("meta", property="og:image")
            if og and og.get("content"): save(folder, "og", urljoin(base, og["content"]), rep)
        except Exception as ex: rep.append(f"site error {ex}")
for C in spec.get("covers", []):
    rep = report.setdefault("cover:" + C["id"], [])
    for slug in C["slugs"]:
        try:
            r = get(f"https://www.igdb.com/games/{slug}")
            if r.status_code != 200: rep.append(f"{slug}: HTTP {r.status_code}"); continue
            soup = BeautifulSoup(r.text, "html.parser")
            og = soup.find("meta", property="og:image"); t = soup.find("meta", property="og:title")
            img = og.get("content") if og else None
            m = re.search(r"images\.igdb\.com/igdb/image/upload/t_[a-z_0-9]+/(co[a-z0-9]+)\.(jpg|png|webp)", r.text)
            rep.append(f"{slug}: title={t.get('content') if t else '?'} og={img} cover={m.group(1) if m else None}")
            cid = m.group(1) if m else (re.search(r"/(co[a-z0-9]+)\.", img or "") or [None, None])[1]
            if cid:
                save(f"{OUT}/covers", C["id"], f"https://images.igdb.com/igdb/image/upload/t_cover_big_2x/{cid}.jpg", rep); break
        except Exception as ex: rep.append(f"{slug}: error {ex}")
for path, url in spec.get("files", {}).items():
    rep = report.setdefault("file:" + path, [])
    d, f = os.path.split(path); name = os.path.splitext(f)[0]
    save(d, name, url, rep)
for u in spec.get("resolve", []):
    rep = report.setdefault("resolve:" + u, [])
    try:
        r = get(u)
        ids = sorted(set(re.findall(r"(?:/reel/|/videos/|video_id\W{1,3}|v=)(\d{9,20})", r.url + " " + r.text[:400000])))[:6]
        og = BeautifulSoup(r.text, "html.parser").find("meta", property="og:url")
        rep.append({"final": r.url, "status": r.status_code, "og": og.get("content") if og else None, "ids": ids, "hist": [h.headers.get("location") for h in r.history][:4]})
    except Exception as ex: rep.append(f"error {ex}")
os.makedirs(OUT, exist_ok=True)
json.dump(report, open(f"{OUT}/report-{os.path.basename(sys.argv[1])}", "w"), indent=1)
print(json.dumps(report, indent=1)[:3000])
