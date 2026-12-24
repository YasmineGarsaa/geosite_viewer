"""QR codes for signs at the geosites: one SVG per site that opens its page in the app.

Run from the project folder:  python platform_tests/testbench/tools/make_qr.py
Writes public/qr/<site id>.svg. The app opens in the phone's language (Hungarian or English).
"""
import json
from pathlib import Path

import qrcode
import qrcode.image.svg

APP = "https://yasminegarsaa.github.io/geosite_viewer/"
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "public" / "qr"
OUT.mkdir(exist_ok=True)

sites = json.loads((ROOT / "public" / "data" / "sites.json").read_text(encoding="utf-8"))
for s in sites:
    if s.get("reserve"):
        continue
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2,
                       image_factory=qrcode.image.svg.SvgPathFillImage)
    qr.add_data(f"{APP}#/site/{s['id']}")
    qr.make(fit=True)
    qr.make_image().save(OUT / f"{s['id']}.svg")
    print("qr", s["id"])
