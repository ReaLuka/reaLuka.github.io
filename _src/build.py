import re, os, shutil, html

ROOT = "/home/claude"
OUT = ROOT + "/realuka.github.io"
SRC = open(ROOT + "/site_src.html", encoding="utf-8").read()
SITE = "https://realuka.github.io"
CV_PATH = "assets/Pavlo-Lukianchuk-CV.pdf"
HAS_CV = os.path.exists(OUT + "/" + CV_PATH)
import time
VER = str(int(time.time()))

# ---------- project catalogue (order = grid order) ----------
TRACKS = {"live": "Live and XR", "games": "Games", "scan": "Scanning"}
P = [
 dict(slug="pink-friday-2", title="Nicki Minaj, Pink Friday 2 World Tour", track="live", ctx="Pagode Studio",
      line="Stage screen scenes for a world tour", cover="pink-friday-2", src=None,
      tags=["Unreal Engine", "VR previews"]),
 dict(slug="space-station", title="Space Station", track="live", ctx="",
      line="A virtual-production space scene, from concept to engine", cover="space-station", src="space-station"),
 dict(slug="gold-mining-simulator-2", title="Gold Mining Simulator 2", track="games", ctx="Code Horizon",
      line="Forests, locations and props for a first-person game", cover="gms2", src="Gold Mining Simulator 2"),
 dict(slug="gloomy-land", title="Gloomy Land", track="games", ctx="Pagode Studio side project",
      line="A cinematic swamp, from prototype to final lighting", cover="gloomy-land", src="gloomy"),
 dict(slug="red-forest", title="Red Forest", track="games", ctx="",
      line="A cinematic with a PCG forest and a ship crash", cover="red-forest", src="red-forest"),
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
 dict(slug="japanese-chest", title="Japanese chest, photogrammetry", track="scan", ctx="Personal project",
      line="From phone photos to a real-time asset", cover="japanese-chest", src="chest"),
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
        <p class="links"><a href="https://www.behance.net/gallery/211401085/Nicki-Minaj-Pink-Friday-2-World-Tour">Project on Behance</a></p>
      </div>
'''
arts["pink-friday-2"] = pf_body

def chips_of(body):
    return re.findall(r'<li>(.*?)</li>', body)

for p in P:
    if p.get("more"):
        p["tags"] = []
        continue
    body = arts[p["src"]] if p["src"] else arts[p["slug"]]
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

# ---------- home ----------
def card(p):
    k = TRACKS[p["track"]] + (", " + p["ctx"] if p["ctx"] else "")
    tags = "|".join(t.lower() for t in p["tags"])
    href = f'work/{p["slug"]}.html'
    if p.get("more"):
        img = '<div class="card-img" aria-hidden="true">+7</div>'
        cls = "card more"
    else:
        img = f'<div class="card-img"><img src="assets/img/cover-{p["cover"]}.jpg" width="900" height="562" loading="lazy" alt=""></div>'
        cls = "card"
    return f'''<a class="{cls}" href="{href}" data-track="{p["track"]}" data-tags="{html.escape(tags, quote=True)}">{img}<div class="card-b"><h3>{html.escape(p["title"])}</h3><p>{html.escape(p["line"])}</p><span class="card-k">{html.escape(k)}</span></div></a>'''

hero2 = hero.replace(
    '<nav class="nav" aria-label="Page"><a href="#live-xr">Live and XR</a><a href="#games">Games</a><a href="#scanning">Scanning</a><a href="#experience">Experience</a><a href="#contact">Contact</a><a href="https://www.behance.net/pasha_lukalex">Behance</a></nav>',
    '<nav class="nav" aria-label="Page"><a href="#work">Work</a><a href="#credits">Credits and tools</a><a href="#experience">Experience</a><a href="#contact">Contact</a><a href="https://www.behance.net/pasha_lukalex">Behance</a></nav>')
assert hero2 != hero
if HAS_CV:
    hero2 = hero2.replace('<a href="#contact">Contact</a>', '<a href="#contact">Contact</a><a href="' + CV_PATH + '" download>CV</a>')
hero2 = hero2.replace('<a href="#gloomy">See how it was made</a>', '<a href="work/gloomy-land.html">See how it was made</a>')
assert "work/gloomy-land.html" in hero2
hero2 = nodl(hero2)

# link credits to project pages
glance2 = glance.replace('<section class="wrap glance" aria-labelledby="glance-h">', '<section id="credits" class="wrap glance" aria-labelledby="glance-h">')
links = {
 "Nicki Minaj, Pink Friday 2 World Tour": "work/pink-friday-2.html",
 "We Will Rock You, Teatr Roma": "work/we-will-rock-you.html",
 "Stańczyk, feature film": "work/stanczyk.html",
 "Gold Mining Simulator 2": "work/gold-mining-simulator-2.html",
 "Dawid Podsiadło, 360 TOUR": "work/more-live-work.html#podsiadlo",
 "MATA TOUR 2022": "work/more-live-work.html#mata",
 "TVN and Warner Bros. Discovery": "work/more-live-work.html#tvn-wbd",
 "Esports World Cup 2024": "work/more-live-work.html#ewc",
 "European Games 2023": "work/more-live-work.html#european-games",
}
for k, v in links.items():
    glance2 = glance2.replace(f"<li><b>{k}</b>", f'<li><b><a href="{v}">{k}</a></b>')
print("linked credits:", glance2.count('<li><b><a href="work/'))

tabs = '''<div class="tabs" role="group" aria-label="Filter projects by area">
    <button type="button" data-track="all" aria-pressed="true">All</button>
    <button type="button" data-track="live" aria-pressed="false">Live and XR</button>
    <button type="button" data-track="games" aria-pressed="false">Games</button>
    <button type="button" data-track="scan" aria-pressed="false">Scanning</button>
  </div>'''
cards = "\n    ".join(card(p) for p in P if not p.get("more"))
work = f'''<section id="work" class="wrap" aria-labelledby="work-h">
  <h2 class="big" id="work-h">Work</h2>
  <p class="sec-lede">Open a project for the full process: stills, clips and what I did.</p>
  {tabs}
  <div class="grid" id="grid">
    {cards}
  </div>
  <p class="more-link">Also on stage and screen: tours, conferences, AR and VR. <a href="work/more-live-work.html">See the other live and XR projects</a></p>
</section>
'''

fbar = '<div class="fbar" id="fbar" role="status" aria-live="polite" hidden><span id="fcount"></span><button type="button" id="fclear">Clear</button></div>\n'
home_desc = "Unreal Engine environment and technical artist in Krakow. Stage and virtual-production scenes, game environments, PCG, photogrammetry and Gaussian Splatting for real-time."
home = (head("Pavlo Lukianchuk | Unreal Engine environment and technical artist", home_desc, "", "gloomy-land-hero-poster.jpg", 0)
        .replace('<link rel="preload" href="assets/fonts', '<link rel="preload" href="assets/img/gloomy-land-hero-poster.jpg" as="image">\n<link rel="preload" href="assets/fonts', 1)
        + "\n" + hero2 + "\n\n<main>\n" + work + "\n" + glance2 + "\n\n" + exp + "\n</main>\n\n" + close + "\n\n" + fbar + tail(0))
if HAS_CV:
    home = home.replace("CV on request.", 'CV: <a href="' + CV_PATH + '" download>download PDF</a>.')
open(OUT + "/index.html", "w", encoding="utf-8").write(home)

# ---------- project pages ----------
os.makedirs(OUT + "/work", exist_ok=True)

def pbar():
    return '''<header class="pbar"><div class="wrap"><a class="brand" href="../index.html">Pavlo Lukianchuk</a><nav aria-label="Site"><a href="../index.html#work">All work</a><a href="../index.html#experience">Experience</a><a href="../index.html#contact">Contact</a></nav></div></header>
'''

def subfooter():
    cv = ('<a href="../' + CV_PATH + '" download>CV</a>') if HAS_CV else ''
    return ('<div class="close sub"><footer><div class="wrap"><span>&copy; Pavlo Lukianchuk</span>'
            '<a href="mailto:pashalukalex@gmail.com">pashalukalex@gmail.com</a>'
            '<a href="https://www.linkedin.com/in/realuka">LinkedIn</a>'
            '<a href="https://www.behance.net/pasha_lukalex">Behance</a>' + cv + '</div></footer></div>\n')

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
        page = (head(f"{title} | Pavlo Lukianchuk", desc, f"work/{p['slug']}.html", "pink-friday-2-screens-carnival.jpg", 1)
                + pbar() + f'''
<main class="wrap proj page-credits">
  <p class="crumb"><a href="../index.html#work">&larr; All work</a></p>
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
  <p class="crumb"><a href="../index.html#work">&larr; All work</a></p>
  {article}
  {pn(i)}
</main>
''' + subfooter() + tail(1))
    open(f"{OUT}/work/{p['slug']}.html", "w", encoding="utf-8").write(page)

# ---------- css and js ----------
css = open(ROOT + "/newsrc/base.css", encoding="utf-8").read() + "\n" + open(ROOT + "/newsrc/extra.css", encoding="utf-8").read()
open(OUT + "/assets/site.css", "w", encoding="utf-8").write(css)
shutil.copy(ROOT + "/newsrc/site.js", OUT + "/assets/site.js")
print("built", len(P), "projects; home bytes", len(home))
