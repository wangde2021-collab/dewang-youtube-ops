#!/usr/bin/env python3
"""Code-driven skeleton (forward kinematics) animation test render.
1280x720, 30fps, 6s. Draws a walking stick figure whose joints are computed
in code each frame (FK with sine walk cycle), plus typing code overlay.
Frames -> ffmpeg libx264 (YouTube-ready). Also exports a 1280x720 thumbnail.
"""
import math, os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1280, 720, 30, 6.0
N = int(FPS * DUR)
OUT_DIR = "/workspace/youtube-ops/output"
THUMB_DIR = "/workspace/youtube-ops/thumbnails"
os.makedirs(OUT_DIR, exist_ok=True); os.makedirs(THUMB_DIR, exist_ok=True)
TMP = "/workspace/youtube-ops/raw/frames_skel"
os.makedirs(TMP, exist_ok=True)

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(p, s):
    try: return ImageFont.truetype(p, s)
    except Exception: return ImageFont.load_default()

# --- skeleton bone lengths (px) ---
L = dict(spine=110, neck=28, head=52, upper_arm=72, fore_arm=66,
         thigh=92, shin=88)
CODE_LINES = [
    "def fk(joint, angle, length):",
    "    rad = math.radians(angle)",
    "    return joint + length * (cos(rad), sin(rad))",
    "# walk cycle: hip = sin(t * speed)",
    "pose = update_skeleton(t)  # 180 frames",
]

def pose(t):
    """Return dict of joint -> (x,y) in canvas coords. Ground at y=560."""
    ph = t * 2 * math.pi * 1.1  # walk cycle phase
    hip = (640 + 60 * math.sin(ph * 0.5), 380 + 10 * abs(math.sin(ph)))
    def seg(p, deg, length):
        r = math.radians(deg)
        return (p[0] + length * math.cos(r), p[1] + length * math.sin(r))
    # spine up (deg -90 = up)
    chest = seg(hip, -90 + 6 * math.sin(ph), L["spine"])
    neck = seg(chest, -90, L["neck"])
    head = seg(neck, -90, L["head"])
    s1, c1 = math.sin(ph), math.sin(ph + math.pi)
    elbowL = seg(chest, 115 + 28 * s1, L["upper_arm"]); handL = seg(elbowL, 140 + 20 * s1, L["fore_arm"])
    elbowR = seg(chest, 65 + 28 * c1, L["upper_arm"]);  handR = seg(elbowR, 40 + 20 * c1, L["fore_arm"])
    kneeL = seg(hip, 90 + 34 * s1, L["thigh"]);  footL = seg(kneeL, 90 + 18 * math.sin(ph + 0.6), L["shin"])
    kneeR = seg(hip, 90 + 34 * c1, L["thigh"]);  footR = seg(kneeR, 90 + 18 * math.sin(ph + math.pi + 0.6), L["shin"])
    return dict(hip=hip, chest=chest, neck=neck, head=head,
                elbowL=elbowL, handL=handL, elbowR=elbowR, handR=handR,
                kneeL=kneeL, footL=footL, kneeR=kneeR, footR=footR)

BONES = [("hip","chest"),("chest","neck"),("neck","head"),
         ("chest","elbowL"),("elbowL","handL"),("chest","elbowR"),("elbowR","handR"),
         ("hip","kneeL"),("kneeL","footL"),("hip","kneeR"),("kneeR","footR")]

def draw_frame(t):
    img = Image.new("RGB", (W, H), (18, 22, 32))
    d = ImageDraw.Draw(img)
    # grid
    for x in range(0, W, 64): d.line([(x,0),(x,H)], fill=(32,38,52), width=1)
    for y in range(0, H, 64): d.line([(0,y),(W,y)], fill=(32,38,52), width=1)
    d.line([(0,560),(W,560)], fill=(90,110,140), width=3)  # ground
    # moving ground ticks
    off = int(t * 140) % 64
    for x in range(-off, W, 64): d.line([(x,560),(x-14,578)], fill=(90,110,140), width=3)
    d.text((48,36), "CODE SKELETON ANIMATION", font=font(SANS_B,44), fill=(240,244,255))
    d.text((48,92), "forward kinematics  ·  joints computed in code, every frame", font=font(SANS,24), fill=(150,175,205))
    # code panel (typing reveal)
    d.rounded_rectangle([48,150,520,360], radius=12, fill=(12,16,24), outline=(70,90,120), width=2)
    shown = min(len(CODE_LINES), int(t / DUR * len(CODE_LINES)) + 1)
    for i, ln in enumerate(CODE_LINES[:shown]):
        d.text((68,172+i*36), ln, font=font(MONO,19), fill=(140,230,170) if i==0 else (200,220,240))
    # skeleton
    P = pose(t)
    for a,b in BONES:
        d.line([P[a],P[b]], fill=(255,190,60), width=9)
        d.line([P[a],P[b]], fill=(255,225,150), width=3)
    for name,(x,y) in P.items():
        d.ellipse([x-11,y-11,x+11,y+11], fill=(80,200,255), outline=(255,255,255), width=2)
    d.ellipse([P["head"][0]-26,P["head"][1]-26,P["head"][0]+26,P["head"][1]+26], outline=(255,120,120), width=4)
    for name in ("hip","chest","head","footL","footR"):
        x,y = P[name]; d.text((x+16,y-10), name, font=font(MONO,16), fill=(170,220,255))
    d.text((48,H-52), f"t = {t:.2f}s   ·   1280x720   ·   30fps   ·   Python + OpenCV/Pillow + ffmpeg", font=font(MONO,20), fill=(140,160,185))
    return img

for i in range(N):
    draw_frame(i/FPS).save(f"{TMP}/f{i:04d}.png")
print(f"rendered {N} frames")

# thumbnail: freeze a mid-stride pose, big title
thumb = Image.new("RGB", (W,H), (18,22,32))
d = ImageDraw.Draw(thumb)
for x in range(0,W,64): d.line([(x,0),(x,H)], fill=(32,38,52), width=1)
for y in range(0,H,64): d.line([(0,y),(W,y)], fill=(32,38,52), width=1)
d.line([(0,560),(W,560)], fill=(90,110,140), width=4)
P = pose(1.4)
# shift skeleton right & scale up around hip
hx,hy = P["hip"]; P = {k:(860+(x-hx)*1.25, 400+(y-hy)*1.25) for k,(x,y) in P.items()}
for a,b in BONES:
    d.line([P[a],P[b]], fill=(255,190,60), width=13)
for name,(x,y) in P.items():
    d.ellipse([x-13,y-13,x+13,y+13], fill=(80,200,255), outline=(255,255,255), width=2)
hx,hy = P["head"]; d.ellipse([hx-32,hy-32,hx+32,hy+32], outline=(255,120,120), width=5)
d.text((56,140), "CODE", font=font(SANS_B,120), fill=(255,255,255))
d.text((56,270), "SKELETON", font=font(SANS_B,96), fill=(255,190,60))
d.text((56,385), "ANIMATION", font=font(SANS_B,96), fill=(255,255,255))
d.text((56,510), "bones drawn by code · FK walk cycle", font=font(SANS,30), fill=(170,200,230))
thumb_path = f"{THUMB_DIR}/skeleton-test-thumb.png"
thumb.save(thumb_path)
print("thumbnail:", thumb_path)
