#!/usr/bin/env python3
"""Hər video üçün sayta uyğun poster (05.12.2026). 720x1280, media/poster-<ad>.jpg.
Videonun bir kadrı qalereya divarı (açıq) və ya gecə səhnəsi (tünd) fonunda kart kimi durur, nömrə Geist 100 ilə.
İşlətmək: python3 make_posters.py
"""
import subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
M = ROOT / "media"; B = ROOT / "build"; B.mkdir(exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H = 720, 1280
# (video, kadrın faizi, tünd?)
ADS = [("pet-bed", .75, False), ("pet-roller", .50, False), ("car-projector", .75, True),
       ("hero-lamp", .25, True), ("helmet-lamp", .75, False), ("washer", .75, False)]

def dur(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(M / f"{v}.mp4")],
                                capture_output=True, text=True).stdout)

for i, (v, pct, dark) in enumerate(ADS, 1):
    d = dur(v); frame = B / f"frame-{v}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d*pct:.2f}", "-i", str(M / f"{v}.mp4"), "-frames:v", "1",
                    "-vf", "scale=720:-2", "-q:v", "2", str(frame)], check=True)
    ink, sub, num = ("#F3F3F1", "#A2A4A9", "rgba(243,243,241,.92)") if dark else ("#111315", "#62656A", "#111315")
    bg = ("radial-gradient(60% 14% at 50% 90%,rgba(255,240,222,.10),transparent 72%),linear-gradient(180deg,#0C0D0F 0%,#121315 58%,#1B1C20 78%,#141518 100%)"
          if dark else
          "radial-gradient(60% 14% at 50% 90%,rgba(255,255,255,.95),rgba(255,255,255,0) 72%),linear-gradient(180deg,#D2D2CE 0%,#DEDEDA 46%,#E9E9E5 70%,#F1F1EE 84%,#ECECE8 100%)")
    beam = "rgba(255,246,236,.10)" if dark else "rgba(255,255,255,.55)"
    html = f"""<!DOCTYPE html><html><head><meta charset=utf-8>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@100..800&family=Geist+Mono:wght@400..600&display=block" rel="stylesheet">
<style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
body{{position:relative;background:{bg};font-family:Geist,sans-serif;color:{ink}}}
.beam{{position:absolute;inset:-6% -40% 30%;background:conic-gradient(from 152deg at 50% 0%,transparent 0deg,{beam} 26deg,transparent 52deg,transparent 360deg);
  -webkit-mask-image:linear-gradient(180deg,#000 20%,transparent 95%)}}
.top{{position:absolute;left:56px;right:56px;top:52px;display:flex;justify-content:space-between;align-items:center;font:500 19px/1 'Geist Mono',monospace;letter-spacing:.06em;color:{sub};text-transform:uppercase}}
.top b{{display:flex;align-items:center;gap:14px;font-weight:500;color:{ink}}}
.top i{{width:14px;height:14px;background:#D8452B;display:block}}
.card{{position:absolute;left:56px;right:56px;top:112px;height:860px;border-radius:30px;overflow:hidden;
  box-shadow:0 0 0 1px rgba({'255,255,255,.10' if dark else '17,19,21,.08'}),0 50px 70px -40px rgba(0,0,0,{'.9' if dark else '.45'})}}
.card img{{width:100%;height:100%;object-fit:cover;display:block}}
.card::after{{content:"";position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 1px 0 rgba(255,255,255,.35);background:linear-gradient(180deg,transparent 70%,rgba(0,0,0,.18))}}
.num{{position:absolute;left:46px;bottom:52px;font:100 250px/.78 Geist,sans-serif;letter-spacing:-.07em;color:{num}}}
.meta{{position:absolute;right:56px;bottom:66px;text-align:right;font:500 20px/1.6 'Geist Mono',monospace;color:{sub}}}
.meta b{{display:block;font:560 30px/1.2 Geist,sans-serif;letter-spacing:-.02em;color:{ink}}}
.rule{{position:absolute;left:56px;right:56px;bottom:292px;height:1px;background:{'rgba(255,255,255,.18)' if dark else 'rgba(17,19,21,.5)'}}}
</style></head><body><span class=beam></span>
<div class=top><b><i></i>Fuad Agalarov</b><span>AI video ad</span></div>
<div class=card><img src="{frame.as_uri()}"></div>
<span class=rule></span>
<div class=num>{i:02d}</div>
<div class=meta><b>0:{round(d):02d}</b>9:16 · sound on</div>
</body></html>"""
    f = B / f"poster-{v}.html"; f.write_text(html); png = B / f"poster-{v}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H}",
                    "--virtual-time-budget=6000", "--allow-file-access-from-files", f"--screenshot={png}", f.as_uri()],
                   check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(png), "-q:v", "3", str(M / f"poster-{v}.jpg")], check=True)
    print(M / f"poster-{v}.jpg")
