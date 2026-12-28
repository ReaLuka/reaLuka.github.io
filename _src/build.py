import re, os, shutil, html

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(ROOT)
SRC = open(ROOT + "/site_src.html", encoding="utf-8").read()
SITE = "https://realuka.github.io"
CV_PATH = "assets/Pavlo-Lukianchuk-CV.pdf"
HAS_CV = os.path.exists(OUT + "/" + CV_PATH)
import time
VER = str(int(time.time()))

# ---------- project catalogue (order = grid order) ----------
TRACKS = {"live": "Live and XR", "games": "Games", "scan": "Scanning", "anim": "Animations"}
P = [
 dict(slug="japanese-chest", title="Japanese chest, photogrammetry", track="scan", ctx="Personal project",
      line="From phone photos to a real-time asset", cover="japanese-chest", src="chest"),
 dict(slug="pink-friday-2", title="Nicki Minaj, Pink Friday 2 World Tour", track="live", ctx="Pagode Studio",
      line="Stage screen scenes for a world tour", cover="pink-friday-2", src=None,
      tags=["Unreal Engine", "VR previews"]),
 dict(slug="space-station", title="Space Station", track="live", ctx="",
      line="A virtual-production space scene, from concept to engine", cover="space-station", src="space-station"),
 dict(slug="gold-mining-simulator-2", title="Gold Mining Simulator 2", track="games", ctx="Code Horizon",
      line="Forests, locations and props for a first-person game", cover="gms2", src="Gold Mining Simulator 2"),
 dict(slug="gloomy-land", title="Gloomy Land", track="anim", ctx="Pagode Studio side project",
      line="A cinematic swamp, from prototype to final lighting", cover="gloomy-land", src="gloomy"),
 dict(slug="red-forest", title="Red Forest", track="anim", ctx="",
      line="A cinematic with a PCG forest and a ship crash", cover="red-forest", src="red-forest"),
 dict(slug="escape", title="Escape", track="anim", ctx="",
      line="A robot tries to jump a gap while hiding from an overseer", cover="escape", src="escape"),
 dict(slug="homecoming", title="Homecoming", track="anim", ctx="University project",
      line="A game intro cutscene in Unreal Engine, from blockout to final", cover="homecoming", src="homecoming"),
 dict(slug="we-will-rock-you", title="We Will Rock You, Teatr Roma", track="live", ctx="Pagode Studio",
      line="Stage scenes for a musical in Warsaw", cover="wwry", src="We Will Rock You, Teatr Roma"),
 dict(slug="stanczyk", title="Stańczyk", track="live", ctx="Pagode Studio",
      line="Virtual-production scenes for a feature film", cover="stanczyk", src="Stańczyk"),
 dict(slug="mission-ares", title="Mission: Ares", track="games", ctx="Personal project",
      line="A Mars rover simulation built in Unreal Engine", cover="mission-ares", src="mission-ares"),
 dict(slug="kurozweki-museum", title="Museum in Kurozwęki", track="live", ctx="Pagode Studio, 2023",
      line="Two interactive stands for a museum", cover="kurozweki", src="Museum in Kurozwęki"),
 dict(slug="weasel-studio", title="Weasel Studio games", track="games", ctx="Student team",
      line="All the 3D for our competition games in Unity", cover="weasel-studio", src="weasel"),
 dict(slug="pan-kleks", title="Pan Kleks Academy", track="live", ctx="",
      line="Festival scenes inspired by a Polish film", cover="pan-kleks", src="Pan Kleks Academy"),
 dict(slug="more-live-work", title="More live and XR work", track="live", ctx="Pagode Studio",
      line="Seven more projects: tours, conferences, AR and VR", cover=None, src=None, more=True),
]

# ---------- extract source pieces ----------
arts = {}
for m in re.finditer(r'<article class="job"(?: id="([^"]+)")?>(.*?)</article>', SRC, re.S):
    body = m.group(2)
    t = re.search(r'<h3>(.*?)</h3>', body, re.S).group(1)
    arts[m.group(1) or t] = body
    arts[t] = body

def between(s, a, b, incl=True):
    i = s.index(a); j = s.index(b, i)
    return s[i:j + len(b)] if incl else s[i + len(a):j]

hero = between(SRC, '<header class="hero">', '</header>')
glance = between(SRC, '<section class="wrap glance"', '</section>')
exp = between(SRC, '<section id="experience"', '</section>')
more_ul = between(SRC, '<ul class="credits">', '</ul>')
close = between(SRC, '<div class="close">', '</footer>') + "\n</div>"
pf_vids = between(SRC, '<div class="vids">', '</div>\n  </div>')  # two facades
pf_imgs = re.findall(r'<img src="assets/img/(pink-friday-2-screens-[a-z]+)\.jpg" width="(\d+)" height="(\d+)" alt="([^"]*)"', SRC)

def nodl(h):
    h = h.replace("<video controls ", '<video controls controlsList="nodownload noremoteplayback" disablepictureinpicture ')
    h = h.replace("<video ", "<video disablepictureinpicture ", 1) if False else h
    h = re.sub(r'<video(?![^>]*controls)([^>]*)>', r'<video disablepictureinpicture\1>', h)
    return h

def addth(h):
    def f(m):
        i=m.group(1)
        return m.group(0)+f'<img class="vid-th" src="https://i.ytimg.com/vi/{i}/maxresdefault.jpg" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.onerror=null;this.src=this.src.replace(\'maxresdefault\',\'hqdefault\')">'
    return re.sub(r'<div class="vid" data-id="([^"]+)"[^>]*>',f,h)

def up(h):
    return re.sub(r'(src|poster|href)="assets/', r'\1="../assets/', h)

# ---------- pink friday page body ----------
caps = ["Screen scene: a dark carnival.", "Screen scene: a night city.", "Screen scene: a rainy forest at night."]
pf_shots = "\n".join(
    f'<figure class="shot"><img src="assets/img/{n}.jpg" width="{w}" height="{h}" loading="lazy" alt="{a}"><figcaption>{caps[i]}</figcaption></figure>'
    for i, (n, w, h, a) in enumerate(pf_imgs))
pf_vids_one = re.sub(r'\s*<div class="vids">|</div>\s*$', '', pf_vids.strip())
pf_body = f'''
      <div class="stack">
        {pf_shots}
        {pf_vids_one}
      </div>
      <div class="txt">
        <h3>Nicki Minaj, Pink Friday 2 World Tour</h3>
        <p class="meta">Pagode Studio, 2024</p>
        <p class="lead">Scenes for the stage screens of the Pink Friday 2 World Tour. I created and rendered them in Unreal Engine and previewed them in a VR program I built.</p>
        <p>My role was Unreal Engine artist at Pagode Studio. The videos below the stills show the screens on stage, from fan recordings.</p>
        <ul class="chips"><li>Unreal Engine</li><li>VR previews</li></ul>
        <p class="links"><a href="https://www.behance.net/gallery/211401085/Nicki-Minaj-Pink-Friday-2-World-Tour" target="_blank" rel="noopener">Project on Behance</a></p>
      </div>
'''
arts["pink-friday-2"] = pf_body


# ---------- project page stack: Final work on top, Process below ----------
from bs4 import BeautifulSoup
import subprocess, json as _json
_dims = {}
def vid_dims(src):
    path = OUT + "/" + src
    if path not in _dims:
        try:
            o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", path])
            s = _json.loads(o)["streams"][0]; _dims[path] = (s["width"], s["height"])
        except Exception:
            _dims[path] = None
    return _dims[path]

FINAL_CAPS = {
    "pink-friday-2": ["Screen scene: a dark carnival.", "Screen scene: a night city.", "Screen scene: a rainy forest at night."],
    "we-will-rock-you": ["A stage scene: a ruined city at night."],
    "kurozweki-museum": ["Spring.", "Summer.", "Autumn.", "Winter at night."],
    "weasel-studio": ["A house in a forest clearing."],
    "pan-kleks": ["The same scene in misty autumn."],
}
NO_FINAL = {"gold-mining-simulator-2"}

def restructure(body, slug=""):
    soup = BeautifulSoup(body, "html.parser")
    # let each clip take the real shape of its video (no black bars)
    for clip in soup.select("div.clip"):
        v = clip.find("video"); s = v.find("source") if v else None
        if not s or "pano" in clip.get("class", []):
            continue
        d = vid_dims(s["src"])
        if d and 1.6 <= d[0] / d[1] <= 2.5 and abs(d[0] / d[1] - 16 / 9) > 0.02:
            clip["style"] = f"aspect-ratio:{d[0]}/{d[1]}"
    stack = soup.find("div", class_="stack")
    txt = soup.find("div", class_="txt")
    if stack:
        kids = [c for c in stack.children if getattr(c, "name", None)]
        if slug in FINAL_CAPS:
            finals = []
            for cap in FINAL_CAPS[slug]:
                hit = [f for f in stack.find_all("figure", class_="shot") if f.find("figcaption") and f.find("figcaption").get_text().strip() == cap]
                assert hit, (slug, cap)
                fig = hit[0]; par = fig.parent
                finals.append(fig.extract())
                if par is not stack and "pair" in par.get("class", []):
                    left = [c for c in par.children if getattr(c, "name", None)]
                    if len(left) == 1:
                        par.replace_with(left[0].extract())
                    elif not left:
                        par.decompose()
            kids = [c for c in stack.children if getattr(c, "name", None)]
        elif slug in NO_FINAL:
            finals = None
        else:
            finals = [kids[0]]; kids = kids[1:]
        if finals and len(kids) >= 1:
            head = soup.new_tag("header", attrs={"class": "job-head"})
            jl = soup.new_tag("div", attrs={"class": "jh-l"}); jr = soup.new_tag("div", attrs={"class": "jh-r"})
            if txt:
                for sel in ("h3", "p.meta"):
                    el = txt.select_one(sel)
                    if el:
                        jl.append(el.extract())
                el = txt.select_one("p.lead")
                if el:
                    jr.append(el.extract())
                if txt.find(True):
                    lab = soup.new_tag("h4", attrs={"class": "stack-k"}); lab.string = "About"
                    txt.insert(0, lab)
            head.append(jl)
            if jr.find(True):
                head.append(jr)
            final = soup.new_tag("section", attrs={"class": "final", "aria-label": "Final work"})
            k = soup.new_tag("h4", attrs={"class": "stack-k"}); k.string = "Final work"
            final.append(k)
            for f in finals:
                final.append(f.extract())
            if len(finals) > 1:
                final["class"] = ["final", "multi"]
            k2 = soup.new_tag("h4", attrs={"class": "stack-k"}); k2.string = "Process"
            stack["class"] = ["stack", "process"]
            stack.insert(0, k2)
            stack.insert_before(head)
            stack.insert_before(final)
    return str(soup)

def chips_of(body):
    return re.findall(r'<li>(.*?)</li>', body)

for p in P:
    if p.get("more"):
        p["tags"] = []
        continue
    body = arts[p["src"]] if p["src"] else arts[p["slug"]]
    body = restructure(body, p["slug"])
    p["body"] = body
    if "tags" not in p:
        p["tags"] = chips_of(body)

# ---------- shared head ----------
def head(title, desc, canon, og_img, depth):
    pre = "../" if depth else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="theme-color" content="#10224a">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:image" content="{SITE}/assets/img/{og_img}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Pavlo Lukianchuk">
<meta property="og:url" content="{SITE}/{canon}">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{SITE}/{canon}">
<link rel="preload" href="{pre}assets/fonts/archivo-latin-wdth-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}assets/site.css?v={VER}">
</head>
<body>
'''

def tail(depth, extra=""):
    pre = "../" if depth else ""
    return f'''{extra}<script src="{pre}assets/site.js?v={VER}" defer></script>
</body>
</html>
'''

def strip_tags(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()

# ---------- scans for the home viewer (order = list order) ----------
# file: GLB in assets/models; poster: still shown before the 3D loads; rot: optional turn around the vertical axis, degrees; thumb: still preview in assets/img; meta: short facts shown in the viewport, split by "|"
MODELS = [
 dict(title="Japanese chest", file="japanese-chest.glb", thumb="scan-japanese-chest-thumb.jpg", poster="scan-japanese-chest-poster.jpg",
      meta="", href="work/japanese-chest.html", rot=0),
]
LIVE = [m for m in MODELS if os.path.exists(OUT + "/assets/models/" + m["file"])]
HAVE_MODELS = bool(LIVE)
MODELS = LIVE or MODELS  # no GLB yet: show the list with a still image instead of the 3D view
THREE_V = "0.187.0"
import hashlib
def mver(m):
    p = OUT + "/assets/models/" + m["file"]
    return hashlib.sha1(open(p, "rb").read()).hexdigest()[:10] if os.path.exists(p) else "0"
def msize(m):
    p = OUT + "/assets/models/" + m["file"]
    return os.path.getsize(p) if os.path.exists(p) else 0

import json, struct
def glb_stats(m):
    """triangles, vertices and the widest texture, read from the GLB header (same numbers the viewer shows)"""
    p = OUT + "/assets/models/" + m["file"]
    if not os.path.exists(p):
        return dict(tris=0, verts=0, tex=0, texh=0)
    d = open(p, "rb").read()
    jl, _ = struct.unpack_from("<II", d, 12)
    j = json.loads(d[20:20 + jl])
    off = 20 + jl
    binc = b""
    if off + 8 <= len(d):
        bl, _ = struct.unpack_from("<II", d, off)
        binc = d[off + 8:off + 8 + bl]
    acc = j.get("accessors", [])
    tris = verts = 0
    uniq = set()
    for me in j.get("meshes", []):
        for pr in me.get("primitives", []):
            pa = acc[pr["attributes"]["POSITION"]]
            pos = pa["count"]
            # vertices the way Blender counts them: unique positions, not the engine's per-UV/normal splits
            if "bufferView" in pa and "KHR_draco_mesh_compression" not in pr.get("extensions", {}):
                bv = j["bufferViews"][pa["bufferView"]]
                o0 = bv.get("byteOffset", 0) + pa.get("byteOffset", 0)
                st = bv.get("byteStride", 12)
                for k in range(pos):
                    uniq.add(tuple(round(c, 5) for c in struct.unpack_from("<3f", binc, o0 + k * st)))
            else:
                uniq.update(("nopos", len(uniq) + k) for k in range(pos))  # compressed positions: fall back to the raw count
            tris += (acc[pr["indices"]]["count"] if "indices" in pr else pos) // 3
    tex = texh = 0
    for im in j.get("images", []):
        if "bufferView" not in im:
            continue
        bv = j["bufferViews"][im["bufferView"]]
        b = binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", b[16:24])
            if w > tex: tex, texh = w, h
        elif b[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(b):
                if b[i] != 0xFF:
                    i += 1; continue
                mk = b[i + 1]
                if mk in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack(">HH", b[i + 5:i + 9])
                    if w > tex: tex, texh = w, h
                    break
                i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    verts = len(uniq)
    return dict(tris=tris, verts=verts, tex=tex, texh=texh)
CDN = f"https://cdn.jsdelivr.net/npm/three@{THREE_V}"

# ---------- home ----------
def card(p, pre=""):
    k = TRACKS[p["track"]] + (", " + p["ctx"] if p["ctx"] else "")
    tags = "|".join(t.lower() for t in p["tags"])
    href = f'{p["slug"]}.html'
    if p.get("more"):
        img = '<div class="card-img" aria-hidden="true">+7</div>'
        cls = "card more"
    else:
        img = f'<div class="card-img"><img src="../assets/img/cover-{p["cover"]}.jpg" width="900" height="562" loading="lazy" alt=""></div>'
        cls = "card"
    return f'''<a class="{cls}" href="{href}" data-track="{p["track"]}{" " + p["also"] if p.get("also") else ""}" data-tags="{html.escape(tags, quote=True)}">{img}<div class="card-b"><h3>{html.escape(p["title"])}</h3><p>{html.escape(p["line"])}</p><span class="card-k">{html.escape(k)}</span></div></a>'''

cv_link = f'<a href="{CV_PATH}" download>CV</a>' if HAS_CV else ''
items = "\n      ".join(
    f'<li><button type="button" class="sv-item" aria-pressed="{str(i == 0 and not HAVE_MODELS).lower()}" data-src="assets/models/{m["file"]}?v={mver(m)}" data-size="{msize(m)}" data-tris="{glb_stats(m)['tris']}" data-verts="{glb_stats(m)['verts']}" data-tex="{glb_stats(m)['tex']}" data-texh="{glb_stats(m)['texh']}" data-poster="assets/img/{m.get("poster", m["thumb"])}" data-thumb="assets/img/{m["thumb"]}" data-meta="{html.escape(m["meta"], quote=True)}" data-href="{m["href"]}" data-rot="{m.get("rot", 0)}">'
    f'<img src="assets/img/{m["thumb"]}" alt="" loading="lazy" width="300" height="300"><b>{html.escape(m["title"])}</b></button></li>'
    for i, m in enumerate(MODELS))
modes = [("lit", "Lit"), ("albedo", "Base color"), ("normal", "Normal"), ("rough", "Roughness"), ("metal", "Metallic"), ("ao", "AO"), ("clay", "Clay"), ("wire", "Wireframe")]
mode_btns = "".join(f'<button type="button" data-mode="{k}" aria-pressed="{str(k == "lit").lower()}"><kbd>{i+1}</kbd><span>{t}</span></button>' for i, (k, t) in enumerate(modes))

# one nav for every page: same items, same order, same look
BEHANCE = "https://www.behance.net/pasha_lukalex"
NAV_HREFS = {
    "home": dict(scans="#animations", work="work/", credits="#credits", exp="#experience", contact="#contact", cv=CV_PATH),
    "work": dict(scans="../index.html#animations", work="index.html", credits="../index.html#credits", exp="../index.html#experience", contact="#contact", cv="../" + CV_PATH),
    "scans": dict(scans="../index.html#animations", work="../work/", credits="../index.html#credits", exp="../index.html#experience", contact="../index.html#contact", cv="../" + CV_PATH),
    "proj": dict(scans="../index.html#animations", work="index.html", credits="../index.html#credits", exp="../index.html#experience", contact="#contact", cv="../" + CV_PATH),
}
def site_nav(kind):
    h = NAV_HREFS[kind]
    cur = {"work": ' aria-current="page"', "proj": ' aria-current="true"'}.get(kind, "")
    cv = f'<a href="{h["cv"]}" download>CV</a>' if HAS_CV else ""
    return (f'<nav class="nav" aria-label="Site"><a href="{h["scans"]}">Animations</a><a href="{h["work"]}"{cur}>All work</a>'
            f'<a href="{h["credits"]}">Credits and tools</a><a href="{h["exp"]}">Experience</a><a href="{h["contact"]}">Contact</a>{cv}<a href="{BEHANCE}">Behance</a></nav>')

sv_section = f'''<section class="sv{"" if HAVE_MODELS else " sv-empty"}" id="sv" aria-label="Photogrammetry viewer" data-draco="{CDN}/examples/jsm/libs/draco/gltf/" data-ver="{VER}">
    <div class="sv-list" id="scans">
      <p class="sv-k">Scans <span>{len(MODELS)}</span></p>
      <ol>
      {items}
      <li class="sv-next">Coming soon</li>
      </ol>
      <p class="sv-help">Drag to orbit. Scroll or pinch to zoom. <b>Shift + drag</b> moves the light. Keys <b>1 to 8</b> switch the view.</p>
    </div>
    <div class="sv-stage">
      <canvas aria-label="Interactive 3D preview of the selected scan"></canvas>
      <img class="sv-poster" src="assets/img/{MODELS[0].get("poster", MODELS[0]["thumb"])}" alt="{html.escape(MODELS[0]["title"])}, still preview">
      {'<button type="button" class="sv-go">Load 3D preview <span></span></button>' if HAVE_MODELS else '<p class="sv-soon">Interactive 3D preview coming soon. <a href="work/japanese-chest.html">See how this scan was made</a></p>'}
      <div class="sv-modes" role="toolbar" aria-label="View mode">{mode_btns}</div>
      <div class="sv-tools">
        <label class="sv-light"><span>Light</span><input type="range" id="sv-light" min="0" max="359" value="46"></label>
        <button type="button" class="sv-reset">Reset view</button>
        <button type="button" class="sv-fs">Full screen</button>
      </div>
      <div class="sv-info"><p class="sv-title"></p><ul class="sv-stats"></ul><p class="sv-acts"><a class="sv-link" href="#" hidden>How it was made</a><a class="sv-dl" href="#" download hidden>Download .glb</a></p></div>
      <div class="sv-load" role="status" aria-live="polite"><span>Loading viewer</span><i></i></div>
      <noscript><p class="sv-noscript">The 3D viewer needs JavaScript. <a href="work/japanese-chest.html">See the scan as images</a>.</p></noscript>
      <p class="sv-nogl-msg">Your browser can't show 3D here. <a href="work/japanese-chest.html">See the scan as images</a>.</p>
    </div>
</section>'''

# ---------- animations on the home page (order = tile order; add a dict to add a tile) ----------
ANIMS = [
 dict(title="Red Forest", audio=True, video="red-forest-crash-loop", poster="red-forest-crash-sequence-poster", w=1600, h=800, href="work/red-forest.html", line="A cinematic with a PCG forest and a ship crash",
      alt="Red Forest, a cinematic made in Unreal Engine: a damaged spaceship crashes over a red forest"),
 dict(title="Escape", video="escape-robot-jump", poster="escape-robot-jump-poster", w=1920, h=1080, href="work/escape.html",
      line="A robot tries to jump a gap while hiding from an overseer",
      alt="A robot in a foggy dystopian city jumps between ledges under a red warning light"),
 dict(title="Gloomy Land", audio=True, video="gloomy-land-hero-loop", poster="gloomy-land-hero-poster", w=1600, h=900, href="work/gloomy-land.html", line="A cinematic swamp, from prototype to final lighting",
      alt="Gloomy Land, a cinematic swamp scene made in Unreal Engine"),
 dict(title="Homecoming", video="homecoming-release-loop", poster="homecoming-release-loop-poster", w=1600, h=900, href="work/homecoming.html", line="A game intro cutscene in Unreal Engine, from blockout to final",
      alt="A cutscene: a woman drives a car along a forest road to a house by the lake"),
]
anim_tiles = "\n".join(
    f'''   <li class="anim"><div class="anim-v"><video disablepictureinpicture data-loop muted loop playsinline preload="metadata" poster="assets/img/{a["poster"]}.jpg" width="{a["w"]}" height="{a["h"]}" aria-label="{html.escape(a["alt"], quote=True)}"><source src="assets/video/{a["video"]}.mp4" type="video/mp4"></video><div class="anim-btns">{('<button type="button" class="anim-btn anim-snd" aria-label="Turn on sound for ' + html.escape(a["title"], quote=True) + '">Unmute</button>') if a.get("audio") else ""}<button type="button" class="anim-btn anim-pause" aria-label="Pause {html.escape(a["title"], quote=True)}">Pause</button></div></div><div class="anim-over"><div><h2 class="anim-t">{html.escape(a["title"])}</h2><p class="anim-l">{html.escape(a["line"])}</p></div>{('<a class="anim-a" href="' + a["href"] + '">See how it was made</a>') if a.get("href") else ""}</div></li>'''
    for a in ANIMS)

hero2 = f'''<header class="hero scan-hero">
 <div class="wrap">
  <div class="hero-top">
    <h1>Pavlo Lukianchuk</h1>
    {site_nav("home")}
  </div>
  <p class="lede"><strong>Photogrammetry and animation 3D artist.</strong> I capture real objects and places as clean 3D assets, and I animate, light and render scenes in Unreal Engine and Blender. Unreal Engine professionally since 2022, Krakow.</p>
  <section id="animations" aria-label="Animations">
   <ul class="anim-grid">
{anim_tiles}
   </ul>
  </section>
 </div>
</header>'''

# hidden page: the 3D scan viewer, not linked from anywhere, kept out of search
def deeper(h):
    return h.replace('"assets/', '"../assets/').replace('"work/', '"../work/')
scans_page = (head("Scans | Pavlo Lukianchuk", "Interactive photogrammetry scans.", "scans/", "japanese-chest-substance-render.jpg", 1)
    .replace('<meta name="theme-color"', '<meta name="robots" content="noindex, nofollow">\n<meta name="theme-color"', 1)
    + f'''<header class="hero scan-hero">
 <div class="wrap">
  <div class="hero-top">
    <h1>Scans</h1>
    {site_nav("scans")}
  </div>
  <p class="lede">Interactive photogrammetry scans. This page is not linked from the main site yet.</p>
  {deeper(sv_section)}
 </div>
</header>
<footer><div class="wrap">&copy; Pavlo Lukianchuk</div></footer>
<script type="importmap">{{"imports":{{"three":"{CDN}/build/three.module.js","three/addons/":"{CDN}/examples/jsm/"}}}}</script>
<script type="module" src="../assets/viewer.js?v={VER}"></script>
<script src="../assets/site.js?v={VER}" defer></script>
</body>
</html>
''')
os.makedirs(OUT + "/scans", exist_ok=True)
open(OUT + "/scans/index.html", "w", encoding="utf-8").write(scans_page)

glance2 = glance.replace('<section class="wrap glance" aria-labelledby="glance-h">', '<section id="credits" class="wrap glance" aria-labelledby="glance-h">')
links = {
 "Nicki Minaj, Pink Friday 2 World Tour": "work/pink-friday-2.html",
 "We Will Rock You, Teatr Roma": "work/we-will-rock-you.html",
 "Stańczyk, feature film": "work/stanczyk.html",
 "Gold Mining Simulator 2": "work/gold-mining-simulator-2.html",
 "TVN and Warner Bros. Discovery": "https://www.behance.net/gallery/167509111/TVN-Warner-Bros-Discovery-Conference",
 "IHF World Men's Handball Championship 2023": "https://www.behance.net/gallery/174435647/IHF-World-Mens-Handball-Championship-2023-AR-Intro",
}
for k, v in links.items():
    ext = ' target="_blank" rel="noopener"' if v.startswith("http") else ""
    glance2 = glance2.replace(f"<li><b>{k}</b>", f'<li><b><a href="{v}"{ext}>{k}</a></b>')
print("linked credits:", glance2.count('<li><b><a href="work/'))

work_teaser = '''<section class="wrap" aria-labelledby="wt-h">
  <h2 class="big" id="wt-h">Work</h2>
  <p class="sec-lede">Stage and virtual-production scenes, game environments and photogrammetry, each with the full process.</p>
  <p class="more-link"><a class="btn-big" href="work/">See all work</a></p>
</section>
'''

home_desc = "Photogrammetry and animation 3D artist in Krakow. Unreal Engine cinematics and environments, stage and virtual-production scenes."
imap = ""  # the 3D viewer lives on the hidden /scans/ page
home = (head("Pavlo Lukianchuk | Photogrammetry and animation 3D artist", home_desc, "", "gloomy-land-hero-poster.jpg", 0)
        + "\n" + hero2 + "\n\n<main>\n" + work_teaser + "\n" + glance2 + "\n\n" + exp + "\n</main>\n\n" + close + "\n\n" + tail(0, imap))
if HAS_CV:
    home = home.replace("CV on request.", 'CV: <a href="' + CV_PATH + '" download>download PDF</a>.')
open(OUT + "/index.html", "w", encoding="utf-8").write(home)

# ---------- work index (the old home grid) ----------
tabs = '''<div class="tabs" role="group" aria-label="Filter projects by area">
    <button type="button" data-track="all" aria-pressed="true">All</button>
    <button type="button" data-track="scan" aria-pressed="false">Scanning</button>
    <button type="button" data-track="anim" aria-pressed="false">Animations</button>
    <button type="button" data-track="games" aria-pressed="false">Games</button>
    <button type="button" data-track="live" aria-pressed="false">Live and XR</button>
  </div>'''
cards = "\n    ".join(card(p) for p in P if not p.get("more"))
work = f'''<section id="work" class="wrap" aria-labelledby="work-h">
  <p class="crumb"><a href="../index.html">&larr; Home</a></p>
  <h1 class="big" id="work-h" style="margin-top:.9rem">Work</h1>
  <p class="sec-lede">Open a project for the full process: stills, clips and what I did.</p>
  {tabs}
  <div class="grid" id="grid">
    {cards}
  </div>
  <p class="more-link">Also on stage and screen: tours, conferences, AR and VR. <a href="more-live-work.html">See the other live and XR projects</a></p>
</section>
'''
glance_w = up(glance2).replace('href="work/', 'href="')
fbar = '<div class="fbar" id="fbar" role="status" aria-live="polite" hidden><span id="fcount"></span><button type="button" id="fclear">Clear</button></div>\n'
os.makedirs(OUT + "/work", exist_ok=True)
wpage = (head("Work | Pavlo Lukianchuk", "Projects by Pavlo Lukianchuk: stage and virtual-production scenes, game environments and photogrammetry.", "work/", "gloomy-land-hero-poster.jpg", 1)
         + '<header class="pbar"><div class="wrap"><a class="brand" href="../index.html">Pavlo Lukianchuk</a>' + site_nav("work") + '</div></header>\n'
         + "<main class=\"work-index\">\n" + work + "\n</main>\n" + "SUBFOOTER" + tail(1))
WORK_PAGE = wpage

# ---------- project pages ----------
def pbar():
    return '<header class="pbar"><div class="wrap"><a class="brand" href="../index.html">Pavlo Lukianchuk</a>' + site_nav("proj") + '</div></header>\n'

def subfooter():
    # the same Contact section as on the home page, so "Contact" in the nav lands on something obvious
    c = up(close)
    if HAS_CV:
        c = c.replace("CV on request.", 'CV: <a href="../' + CV_PATH + '" download>download PDF</a>.')
    return c + "\n"

def pn(i):
    prev = P[(i - 1) % len(P)]; nxt = P[(i + 1) % len(P)]
    return f'''<nav class="pn" aria-label="Other projects"><a href="{prev["slug"]}.html"><span>Previous project</span><b>{html.escape(prev["title"])}</b></a><a class="nx" href="{nxt["slug"]}.html"><span>Next project</span><b>{html.escape(nxt["title"])}</b></a></nav>
'''

for i, p in enumerate(P):
    if p.get("more"):
        ul = up(more_ul)
        ids = [("Dawid Podsiadło, 360 TOUR", "podsiadlo"), ("MATA TOUR 2022", "mata"), ("TVN, Warner Bros. Discovery conference", "tvn-wbd"),
               ("Esports World Cup 2024, Riyadh", "ewc"), ("European Games Krakow-Małopolska 2023", "european-games")]
        for t, idv in ids:
            ul = ul.replace(f"<li><b>{t}</b>", f'<li id="{idv}"><b>{t}</b>', 1)
        assert ul.count('<li id=') == 5, ul.count('<li id=')
        title = p["title"]
        desc = "Tours, conferences, AR and VR projects I worked on at Pagode Studio."
        page = (head(f"{title} | Pavlo Lukianchuk", desc, f"work/{p['slug']}.html", "cover-pink-friday-2.jpg", 1)
                + pbar() + f'''
<main class="wrap proj page-credits">
  <p class="crumb"><a href="index.html">&larr; All work</a></p>
  <h1 class="big" style="margin-top:.9rem">{title}</h1>
  <p class="sec-lede">Other live and XR projects I worked on at Pagode Studio, beyond the ones with their own page.</p>
  {ul}
  {pn(i)}
</main>
''' + subfooter() + tail(1))
    else:
        body = p["body"]
        body = re.sub(r'<h3>(.*?)</h3>', r'<h1>\1</h1>', body, count=1, flags=re.S)
        body = addth(up(nodl(body)))
        lead = re.search(r'class="lead">(.*?)</p>', body, re.S)
        desc = strip_tags(lead.group(1)) if lead else p["line"]
        article = f'<article class="job" id="{p["slug"]}">{body}</article>'
        page = (head(f"{p['title']} | Pavlo Lukianchuk", desc, f"work/{p['slug']}.html", f"cover-{p['cover']}.jpg", 1)
                + pbar() + f'''
<main class="wrap proj">
  <p class="crumb"><a href="index.html">&larr; All work</a></p>
  {article}
  {pn(i)}
</main>
''' + subfooter() + tail(1))
    open(f"{OUT}/work/{p['slug']}.html", "w", encoding="utf-8").write(page)

open(OUT + "/work/index.html", "w", encoding="utf-8").write(WORK_PAGE.replace("SUBFOOTER", subfooter()))

# ---------- css and js ----------
css = "\n".join(open(ROOT + f"/{n}.css", encoding="utf-8").read() for n in ("base", "extra", "viewer"))
open(OUT + "/assets/site.css", "w", encoding="utf-8").write(css)
shutil.copy(ROOT + "/site.js", OUT + "/assets/site.js")
shutil.copy(ROOT + "/viewer.js", OUT + "/assets/viewer.js")
shutil.copy(ROOT + "/viewer-core.js", OUT + "/assets/viewer-core.js")

# ---------- version media URLs so browsers never keep an old file ----------
import hashlib, glob
_h = {}
def _ver(rel):
    f = OUT + "/" + rel
    if f not in _h:
        _h[f] = hashlib.md5(open(f, "rb").read()).hexdigest()[:8] if os.path.exists(f) else ""
    return _h[f]
_pat = re.compile(r'((?:\.\./)?)(assets/(?:video|img)/[^"\'\s)?]+\.(?:mp4|jpg|png|webp))(?=["\'\s)])')
for f in glob.glob(OUT + "/*.html") + glob.glob(OUT + "/work/*.html") + glob.glob(OUT + "/scans/*.html"):
    t = open(f, encoding="utf-8").read()
    t2 = _pat.sub(lambda m: m.group(1) + m.group(2) + ("?v=" + _ver(m.group(2)) if _ver(m.group(2)) else ""), t)
    if t2 != t:
        open(f, "w", encoding="utf-8").write(t2)
print("built", len(P), "projects; home bytes", len(home))
