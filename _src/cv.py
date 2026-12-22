#!/usr/bin/env python3
"""Builds assets/Pavlo-Lukianchuk-CV.pdf (one A4 page, ReportLab). Run: python3 _src/cv.py"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

FD = "/usr/share/fonts/truetype/crosextra/"
for n, f in (("C", "Carlito-Regular.ttf"), ("CB", "Carlito-Bold.ttf"), ("CI", "Carlito-Italic.ttf")):
    pdfmetrics.registerFont(TTFont(n, FD + f))
pdfmetrics.registerFontFamily("C", normal="C", bold="CB", italic="CI", boldItalic="CB")

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "Pavlo-Lukianchuk-CV.pdf")
W, H = A4
NAVY = Color(27 / 255, 43 / 255, 75 / 255)
BLUE = Color(47 / 255, 95 / 255, 167 / 255)
BG = Color(237 / 255, 239 / 255, 242 / 255)
INK = HexColor("#1b2b4b")
BODY = HexColor("#2a2f3a")
MUTED = HexColor("#5b6475")
SIDE_W = 190
SX, MX, MR = 18, 216, W - 18
MW = MR - MX
SW = SIDE_W - 2 * SX + 6

S = 9.5
side_body = ParagraphStyle("sb", fontName="C", fontSize=S, leading=12.5, textColor=HexColor("#e8ecf4"))
side_sub = ParagraphStyle("ss", parent=side_body, fontName="CB", textColor=HexColor("#ffffff"))
side_item = ParagraphStyle("si", parent=side_body, leftIndent=9, bulletIndent=0)
main_body = ParagraphStyle("mb", fontName="C", fontSize=S, leading=12.35, textColor=BODY)
bullet = ParagraphStyle("bl", parent=main_body, leftIndent=11, bulletIndent=1)
job = ParagraphStyle("jb", fontName="CB", fontSize=10.5, leading=13, textColor=INK)
meta = ParagraphStyle("mt", fontName="CI", fontSize=S, leading=12, textColor=MUTED)

# ------------------------------------------------------------------ content
TITLE = "Photogrammetry &amp; Real-Time 3D Artist | Unreal Engine"
PROFILE = (
    "3D artist with 3+ years of production experience in Unreal Engine, focused on bringing real-world "
    "objects and spaces into real-time: photogrammetry (RealityCapture, Gaussian Splatting), scan cleanup, "
    "retopology, texturing and optimization for engine budgets. Background in live-event visuals, VR/AR and "
    "game environments, including scenes for the stage screens of Nicki Minaj's Pink Friday 2 World Tour. "
    "Looking to grow in scanning and capture; open to motion capture. "
    "Interactive scans: <link href='https://realuka.github.io' color='#2f5fa7'>realuka.github.io</link>"
)

CONTACT = ["Krak&oacute;w, Poland", "pashalukalex@gmail.com", "linkedin.com/in/realuka",
           "behance.net/pasha_lukalex", "realuka.github.io"]

SKILLS = [
    ("Capture", "RealityCapture, Gaussian Splatting, scan cleanup, retopology (Blender), baking, PBR texturing, Lightroom"),
    ("Engine", "Unreal Engine 4 and 5: Blueprints, Sequencer, Niagara, PCG, Nanite, Lumen, landscape tools, HLSL materials. Unity"),
    ("DCC", "Blender, Substance Painter, Photoshop, World Creator, Gaea, EmberGen"),
    ("Pipeline", "Perforce, Diversion, GitHub, profiling and optimization"),
]
EDU = [("Engineering degree, Applied Computer Science", "(Computer Games and Media)<br/>Uniwersytet DSW Ideis Krak&oacute;w (formerly WSEI)<br/>Oct 2024 - expected 2027"),
       ("IT Technician", "TEB Edukacja, 2018 - 2022")]
LANGS = ["English (B2/C1)", "Polish (C2)", "Russian (native)", "Ukrainian (B2/C1)"]
ACH = ["2nd place, KrakJam 2026 (Weasel Studio)", "9th place, Cyberiada Games Competition 2024-2025", "Finalist, ZTGK"]
INTERESTS = ["Subnautica and story-driven single-player games", "Daft Punk music (and one cosplay)", "Personal Unreal Engine projects"]

JOBS = [
    ("3D Artist, Code Horizon S.A.", "Poland, remote \u00b7 Jun 2025 - present", [
        "Build environments and levels in Unreal Engine 5 for a commercial game project, from blockout to final lighting.",
        "Create and integrate 3D assets (Blender, Substance Painter) within real-time budgets.",
        "Develop gameplay and tool Blueprints and Niagara systems used daily by artists and designers.",
        "Prototype PCG-based biome generation for large open environments; optimize assets, lighting and scenes for stable performance on target hardware.",
    ]),
    ("Unreal Engine Artist, Pagode Studio", "Krak&oacute;w \u00b7 Jun 2022 - Sep 2024", [
        "Produced photogrammetry assets with RealityCapture and Gaussian Splatting: capture, alignment, cleanup, retopology and optimization for real-time use in Unreal.",
        "Created and rendered Unreal Engine scenes for the stage screens of Nicki Minaj's Pink Friday 2 World Tour, and to the artists' music for the intro of the European Games Krak&oacute;w-Ma&lstrok;opolska 2023.",
        "Built a VR program to simulate and visualize the 360-degree stage of Dawid Podsiad&lstrok;o's 360 TOUR in a virtual world, also used to preview tour scenes.",
        "Built the We Will Rock You (Teatr Roma) stage scenes with the director and actors: blockouts, modeling, materials, animation, Blueprints and VR previews.",
        "Built AR graphics as Blueprint widgets for the Esports World Cup 2024 (Riyadh): real-time entry of match results and player data, plus an AR intro.",
        "Composed, lit and rendered a library scene with Niagara and EmberGen fire for the MATA TOUR 2022 main screen. Made EmberGen fire and models for a TVN and Warner Bros. Discovery conference; worked on the IHF World Men's Handball Championship 2023 AR intro.",
    ]),
    ("Technical and Environment Artist, Weasel Studio (student team)", "Krak&oacute;w \u00b7 Oct 2024 - present", [
        "Own all 3D for competition games: modeling, shaders, Substance Painter textures, landscapes and optimization in Unity.",
        "Results: 2nd place at KrakJam 2026 and 9th place at Cyberiada 2024-2025.",
    ]),
]
PROJECTS = [
    ("Japanese chest (photogrammetry):", "scanned with RealityCapture, retopologized to 2,140 tris with 2048 &times; 2048 PBR textures (Substance Painter), delivered as an interactive web viewer."),
    ("Red Forest:", "cinematic scene with the camera planned from tracked footage, a spline-based PCG forest, photogrammetry assets, and a Sequencer and Niagara crash sequence."),
    ("Space Station:", "virtual-production scene with a self-modeled and textured station, depth decals, layered planet shaders, Niagara asteroids, and Nanite and Lumen lighting."),
    ("Sta&nacute;czyk (feature film, dir. Piotr Jaworski):", "virtual-production scenes built per camera angle and optimized for real-time camera movement."),
    ("Museum in Kurozw&eogon;ki, Poland (Pagode Studio, 2023):", "animated four-season landscape behind a museum model, and modeled books for a page-turning stand."),
]


def para(c, text, style, x, y, w):
    p = Paragraph(text, style)
    _, h = p.wrap(w, 1000)
    p.drawOn(c, x, y - h)
    return y - h


def build(path=OUT):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle("Pavlo Lukianchuk - CV")
    c.setAuthor("Pavlo Lukianchuk")
    c.setFillColor(BG); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(NAVY); c.rect(0, 0, SIDE_W, H, stroke=0, fill=1)
    c.setFillColor(BLUE); c.rect(SIDE_W, H - 6, W - SIDE_W, 6, stroke=0, fill=1)

    # sidebar
    def sh(y, t):
        c.setFillColor(HexColor("#ffffff")); c.setFont("CB", 11); c.drawString(SX, y - 9, t)
        return y - 22
    y = H - 42
    y = sh(y, "CONTACT")
    for t in CONTACT:
        y = para(c, t, side_body, SX, y, SW)
    y -= 14
    y = sh(y, "SKILLS")
    for h, t in SKILLS:
        y = para(c, h, side_sub, SX, y, SW)
        y = para(c, t, side_body, SX, y, SW) - 3
    y -= 8
    y = sh(y, "EDUCATION")
    for h, t in EDU:
        y = para(c, h, side_sub, SX, y, SW)
        y = para(c, t, side_body, SX, y, SW) - 3
    y -= 8
    y = sh(y, "LANGUAGES")
    for t in LANGS:
        y = para(c, t, side_item, SX, y, SW) if False else para(c, "<bullet>&bull;</bullet>" + t, side_item, SX, y, SW)
    y -= 12
    y = sh(y, "ACHIEVEMENTS")
    for t in ACH:
        y = para(c, "<bullet>&bull;</bullet>" + t, side_item, SX, y, SW)
    y -= 12
    y = sh(y, "INTERESTS")
    for t in INTERESTS:
        y = para(c, "<bullet>&bull;</bullet>" + t, side_item, SX, y, SW)
    side_end = y

    # main
    c.setFillColor(INK); c.setFont("CB", 28); c.drawString(MX, H - 41 - 22, "Pavlo Lukianchuk")
    c.setFillColor(BLUE); c.setFont("CB", 12)
    # title may be long: shrink to fit the column
    t = TITLE.replace("&amp;", "&")
    fs = 12
    while pdfmetrics.stringWidth(t, "CB", fs) > MW and fs > 9:
        fs -= 0.25
    c.setFont("CB", fs); c.drawString(MX, H - 69 - 9, t)

    def mh(y, t):
        c.setFillColor(INK); c.setFont("CB", 11.5); c.drawString(MX, y - 10, t)
        return y - 22
    y = H - 93
    y = mh(y, "PROFILE")
    y = para(c, PROFILE, main_body, MX, y, MW) - 10
    y = mh(y, "EXPERIENCE")
    for title, m, bl in JOBS:
        y = para(c, title, job, MX, y, MW)
        y = para(c, m, meta, MX, y, MW) - 1
        for b in bl:
            y = para(c, "<bullet>&bull;</bullet>" + b, bullet, MX, y, MW) - 1
        y -= 7
    y -= 1
    y = mh(y, "SELECTED PROJECTS")
    for h, t in PROJECTS:
        y = para(c, f"<bullet>&bull;</bullet><b>{h}</b> {t}", bullet, MX, y, MW) - 1
    y -= 2
    y = para(c, "Details and images: <link href='https://realuka.github.io' color='#2f5fa7'>realuka.github.io</link>", main_body, MX, y, MW)
    c.showPage(); c.save()
    return y, side_end


if __name__ == "__main__":
    ym, ys = build()
    print("main column ends at y=%.1f, sidebar at y=%.1f (bottom margin 18)" % (ym, ys))
