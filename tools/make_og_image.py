#!/usr/bin/env python3
"""Build assets/og-image.jpg (1200x630) for the LumenDesk site via HTML + headless Chromium.

Sources: assets/icon-512.png and assets/desktop-home.webp (demo-data home screen).
Colours from the app stylesheet: bg #0c0c0e, accent #7b61ff.
"""
import base64, io, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
A = HERE.parent / "assets"
SCALE = 2
BG, ACCENT = "#0c0c0e", "#a78bfa"
FONT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"

def uri(p, fmt="PNG"):
    im = Image.open(p).convert("RGB" if fmt != "PNG" else "RGBA")
    buf = io.BytesIO(); im.save(buf, fmt); 
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()

HTML = f"""<!doctype html><html><head><style>
@font-face {{ font-family:'InterOG'; src:url('file://{FONT}'); font-weight:100 900; }}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1200px;height:630px;overflow:hidden;background:{BG}}}
body{{font-family:'InterOG','Inter','DejaVu Sans',sans-serif;color:#F5F5F7;position:relative}}
.glow{{position:absolute;right:-160px;top:-120px;width:840px;height:840px;background:radial-gradient(circle,rgba(123,97,255,.30) 0%,rgba(123,97,255,0) 62%)}}
.left{{position:absolute;left:60px;top:60px;bottom:60px;width:520px;display:flex;flex-direction:column;justify-content:center}}
.brand{{display:flex;align-items:center;gap:20px;margin-bottom:34px}}
.brand img{{width:96px;height:96px;border-radius:22px;box-shadow:0 0 0 1px rgba(167,139,250,.4),0 10px 30px rgba(0,0,0,.5)}}
.brand span{{font-size:44px;font-weight:800;letter-spacing:-.01em}}
h1{{font-size:56px;line-height:1.08;font-weight:800;letter-spacing:-.025em}}
h1 em{{font-style:normal;color:{ACCENT}}}
.sub{{margin-top:26px;font-size:26px;font-weight:500;color:#B9B9C6}}
.fine{{margin-top:22px;font-size:17px;color:#8e8e93}}
.win{{position:absolute;left:640px;top:150px;width:500px;border-radius:14px;overflow:hidden;background:#0c0c0e;
 box-shadow:0 0 0 2px #2c2c36,0 30px 80px rgba(0,0,0,.65)}}
.win img{{display:block;width:100%}}
</style></head><body>
<div class="glow"></div>
<div class="left">
 <div class="brand"><img src="{uri(A/'icon-512.png')}"><span>LumenDesk</span></div>
 <h1>Your lights, <em>one&nbsp;window</em></h1>
 <div class="sub">Works with Philips Hue. For Windows and Mac.</div>
 <div class="fine">Not affiliated with Signify or Philips Hue.</div>
</div>
<div class="win"><img src="{uri(A/'desktop-home.webp','JPEG')}"></div>
</body></html>"""

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width":1200,"height":630}, device_scale_factor=SCALE)
        pg.set_content(HTML); pg.wait_for_timeout(500)
        png = pg.screenshot(); b.close()
    im = Image.open(io.BytesIO(png)).convert("RGB").resize((1200,630), Image.LANCZOS)
    out = A / "og-image.jpg"; im.save(out, quality=88, optimize=True); print(out, out.stat().st_size)

if __name__ == "__main__":
    main()
