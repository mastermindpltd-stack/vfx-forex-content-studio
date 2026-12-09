from pathlib import Path
import os, requests
from did_avatar import render_talking_avatar

avatar=os.environ["VFX_AVATAR_IMAGE_URL"].strip()
probe=requests.get(avatar,timeout=30)
probe.raise_for_status()
ctype=probe.headers.get("content-type","").lower()
if "image/jpeg" not in ctype and "image/jpg" not in ctype:
    raise RuntimeError(f"Presenter URL is not served as JPEG: content-type={ctype!r}")
if len(probe.content)<10000 or not probe.content.startswith(b"\xff\xd8\xff"):
    raise RuntimeError("Presenter URL did not return valid JPEG bytes")
print(f"Presenter image verified: {len(probe.content)} bytes; {ctype}")
out=Path("dist/presenter-sample")
render_talking_avatar(avatar,"வணக்கம்! Forex trading-ல் risk management ஏன் முக்கியம் என்பதை இன்று எளிமையாகப் பார்க்கலாம்.","ta-IN-ValluvarNeural",out/"VFX_FOREX_Presenter_Tamil.mp4")
render_talking_avatar(avatar,"Welcome to VFX Forex. Today, let's understand why risk management matters in every trade.","en-US-GuyNeural",out/"VFX_FOREX_Presenter_English.mp4")
print("Both Tamil and English presenter videos rendered.")
