from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os, json, zipfile, subprocess, asyncio, random, textwrap, datetime, re
from io import BytesIO

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"dist"; WORK=ROOT/"work"; DATA=ROOT/"data"
OUT.mkdir(exist_ok=True); WORK.mkdir(exist_ok=True); DATA.mkdir(exist_ok=True)
NAVY="#08111F"; PANEL="#12233A"; GOLD="#D8B85F"; GREEN="#B7F34A"; WHITE="#F5F7FB"; MUTED="#B3BECD"
TODAY=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
LEDGER=DATA/"topic_ledger.json"
ledger=json.loads(LEDGER.read_text()) if LEDGER.exists() else {"topics":[]}
SEEDS=[
("Forex spread explained","Spread is the difference between bid and ask. It is a trading cost, not a hidden profit source.","ஸ்பிரெட் என்பது Bid மற்றும் Ask விலைகளுக்கிடையிலான வித்தியாசம். இது ஒரு trading cost; லாபம் அல்ல."),
("Why position sizing matters","Position size connects your stop distance to the amount you could lose. Decide risk before entry.","Position size என்பது stop distance மற்றும் ஏற்படக்கூடிய இழப்பை இணைக்கிறது. Entry முன்பே risk-ஐ தீர்மானிக்கவும்."),
("Support and resistance basics","Support and resistance are zones where price has reacted before. They are areas to observe, not guarantees.","Support மற்றும் Resistance என்பது விலை முன்பு எதிர்வினை காட்டிய பகுதிகள். அவை உறுதியான reversal signal அல்ல."),
("What a stop loss does","A stop loss is an exit instruction designed to limit risk. Gaps and slippage can affect the final fill.","Stop loss என்பது risk-ஐ கட்டுப்படுத்த உதவும் exit instruction. Gap மற்றும் slippage காரணமாக execution மாறலாம்."),
("Trend versus range","A trending market makes directional progress; a range moves between boundaries. Identify conditions before choosing a setup.","Trend market ஒரு திசையில் நகரும்; Range market ஒரு எல்லைக்குள் நகரும். Setup தேர்வுக்கு முன் market condition அறியவும்."),
("Risk to reward explained","Risk-to-reward compares potential loss with a planned target. It does not predict whether a trade will win.","Risk-to-reward என்பது திட்டமிட்ட இழப்பையும் இலக்கையும் ஒப்பிடுகிறது. இது trade வெற்றி பெறுமா என்று கணிக்காது."),
("Breakout retest concept","A retest happens when price revisits a broken level. Wait for evidence; not every breakout retests cleanly.","Breakout ஆன level-ஐ விலை மீண்டும் அணுகுவது retest. உறுதிப்படுத்தல் வரும் வரை காத்திருக்கவும்."),
("Trading journal essentials","Record setup, entry reason, risk, exit and emotions. Review a sample of trades instead of judging one result.","Setup, entry காரணம், risk, exit, உணர்வுகள் ஆகியவற்றை journal-ல் பதிவு செய்யுங்கள். ஒரு trade வைத்து முடிவு செய்ய வேண்டாம்."),
("Leverage and margin","Leverage magnifies exposure relative to deposited margin. It can magnify losses as well as gains.","Leverage குறைந்த margin-ல் அதிக exposure தருகிறது. லாபத்தைப் போல இழப்பையும் பெரிதாக்கலாம்."),
("Trading psychology: FOMO","FOMO can push traders to chase price. A written plan helps separate a valid setup from urgency.","FOMO காரணமாக விலையைத் துரத்தும் நிலை வரலாம். எழுதப்பட்ட plan அவசரத்தையும் சரியான setup-ஐயும் பிரிக்க உதவும்.")
]
def font(sz,bold=False):
    # Resolve the installed Tamil font through fontconfig instead of assuming
    # a distro-specific filename. RAQM enables proper complex-script shaping.
    family = "Noto Sans Tamil:style=Bold" if bold else "Noto Sans Tamil:style=Regular"
    try:
        p = subprocess.check_output(["fc-match", "-f", "%{file}", family], text=True).strip()
        if p and Path(p).exists():
            layout = getattr(ImageFont, "Layout", None)
            engine = layout.RAQM if layout and hasattr(layout, "RAQM") else None
            return ImageFont.truetype(p, sz, layout_engine=engine) if engine is not None else ImageFont.truetype(p, sz)
    except Exception:
        pass
    fallback = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if Path(fallback).exists():
        return ImageFont.truetype(fallback, sz)
    raise RuntimeError("Tamil font unavailable: install fonts-noto-core and fontconfig")
def wrap(draw,txt,f,maxw):
    words=txt.split(); lines=[]; cur=""
    for w in words:
        test=(cur+" "+w).strip()
        if draw.textbbox((0,0),test,font=f)[2]<=maxw: cur=test
        else:
            if cur: lines.append(cur)
            cur=w
    if cur: lines.append(cur)
    return lines
def canvas(title,body,tag,idx=1,total=1):
    im=Image.new("RGB",(1080,1350),NAVY); d=ImageDraw.Draw(im)
    d.rounded_rectangle((26,26,1054,1324),radius=30,outline=GOLD,width=3)
    d.text((70,65),"VFX",font=font(64,True),fill=GREEN)
    d.text((245,91),"FOREX  /  EDUCATION",font=font(22,True),fill=GOLD)
    d.line((70,165,1010,165),fill="#35465B",width=2)
    d.text((70,210),tag.upper(),font=font(22,True),fill=GREEN)
    y=285
    for line in wrap(d,title,font( sixty:=58,True),900):
        d.text((70,y),line,font=font(58,True),fill=WHITE); y+=76
    y+=25
    for line in wrap(d,body,font(32),900):
        d.text((70,y),line,font=font(32),fill="#D2D9E3"); y+=54
    d.rounded_rectangle((70,1070,1010,1170),radius=18,fill=PANEL,outline="#3A4C62",width=2)
    d.text((100,1098),"LEARN THE MARKET. RESPECT THE RISK.",font=font(23,True),fill=GOLD)
    d.text((70,1230),"@VFXFOREX  ·  EDUCATIONAL CONTENT ONLY",font=font(18,True),fill=MUTED)
    return im
def generate_voice(text,path,voice="en-US-GuyNeural"):
    async def run():
        import edge_tts
        await edge_tts.Communicate(text,voice).save(str(path))
    asyncio.run(run())
def make_reel(topic,script,lang,idx):
    folder=WORK/f"reel_{idx}"; folder.mkdir(exist_ok=True)
    audio=folder/"voice.mp3"
    voice="ta-IN-ValluvarNeural" if lang=="TA" else "en-US-GuyNeural"
    generate_voice(script,audio,voice)
    # Premium talking-presenter path: requires D-ID API key and a public portrait URL.
    did_key=os.getenv("D_ID_API_KEY","").strip()
    avatar_url=os.getenv("VFX_AVATAR_IMAGE_URL","").strip()
    if did_key and avatar_url:
        from did_avatar import render_talking_avatar
        raw_video=folder/"presenter_raw.mp4"
        render_talking_avatar(avatar_url,script,voice,raw_video)
        video=folder/"reel.mp4"
        font_path=subprocess.check_output(["fc-match","-f","%{file}","DejaVu Sans:style=Bold"],text=True).strip()
        vf=(f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            f"drawtext=fontfile='{font_path}':text='VFX FOREX':fontcolor=0xD8B85F:fontsize=42:x=70:y=75:box=1:boxcolor=0x08111F@0.70:boxborderw=18,"
            f"drawtext=fontfile='{font_path}':text='FOLLOW FOR PRACTICAL FOREX EDUCATION':fontcolor=0xB7F34A:fontsize=25:x=(w-text_w)/2:y=h-130:box=1:boxcolor=0x08111F@0.75:boxborderw=16")
        subprocess.run(["ffmpeg","-y","-i",str(raw_video),"-vf",vf,"-c:v","libx264","-preset","medium","-crf","20","-c:a","aac","-b:a","160k","-movflags","+faststart",str(video)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        subprocess.run(["ffmpeg","-y","-i",str(video),"-vn","-q:a","2",str(audio)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        (folder/"voiceover_script.txt").write_text(script,encoding="utf-8")
        return video
    # Fallback prototype: typography-only reel when avatar credentials are not configured.
    frames=folder/"frames"; frames.mkdir(exist_ok=True)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],check=True,capture_output=True,text=True)
    duration=float(probe.stdout.strip())
    frame_count=max(75,int(duration*25)+25)
    for i in range(frame_count):
        im=Image.new("RGB",(1080,1920),NAVY); d=ImageDraw.Draw(im)
        d.text((70,90),"VFX  /  FOREX",font=font(38,True),fill=GOLD)
        d.rounded_rectangle((60,300,1020,1450),radius=38,fill=PANEL,outline=GREEN,width=3)
        d.text((110,390),f"{i+1:02d}",font=font(34,True),fill=GREEN)
        y=510
        for line in wrap(d,topic,font(66,True),800):
            d.text((110,y),line,font=font(66,True),fill=WHITE); y+=88
        d.line((110,950,900,950),fill=GOLD,width=4)
        copy=script[:170]
        y=1010
        for line in wrap(d,copy,font(34),800)[:5]:
            d.text((110,y),line,font=font(34),fill="#D5DDE8"); y+=55
        d.text((70,1760),"FOLLOW FOR PRACTICAL FOREX EDUCATION",font=font(26,True),fill=GREEN)
        im.save(frames/f"{i:04d}.png")
    video=folder/"reel.mp4"
    subprocess.run(["ffmpeg","-y","-framerate","25","-i",str(frames/"%04d.png"),"-i",str(audio),"-vf","scale=1080:1920","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",str(video)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    (folder/"voiceover_script.txt").write_text(script,encoding="utf-8")
    return video
def ai_ideas():
    key=os.getenv("OPENAI_API_KEY")
    if not key: return []
    try:
        from openai import OpenAI
        client=OpenAI(api_key=key)
        response=client.chat.completions.create(model="gpt-4o-mini",temperature=.8,messages=[{"role":"system","content":"Create exactly 5 educational Forex topics for a Tamil+English Instagram account. Never give signals, entry prices, predictions, profit claims or advice. Return JSON array objects: topic,en,ta. Short, accurate, beginner-friendly."},{"role":"user","content":"Generate fresh, non-repeating educational topics. Avoid: "+", ".join(ledger["topics"][-80:])}])
        raw=response.choices[0].message.content
        raw=re.sub(r"^\s*\x60{3}json|\x60{3}\s*$","",raw.strip())
        return json.loads(raw)
    except Exception as e:
        print("AI fallback:",e); return []
ideas=ai_ideas()
topics=[]
for item in ideas:
    if isinstance(item,dict) and item.get("topic") and item["topic"].lower() not in [x.lower() for x in ledger["topics"]]:
        topics.append((item["topic"],item.get("en",""),item.get("ta","")))
for seed in SEEDS:
    if len(topics)>=5: break
    if seed[0].lower() not in [x.lower() for x in ledger["topics"]] and seed[0].lower() not in [x[0].lower() for x in topics]: topics.append(seed)
if len(topics)<5: topics=(topics+SEEDS)[:5]
pack=WORK/"pack"; pack.mkdir(exist_ok=True)
captions=[]
for i,(topic,en,ta) in enumerate(topics[:5],1):
    folder=pack/f"{i:02d}_{re.sub(r'[^a-z0-9]+','_',topic.lower()).strip('_')}"; folder.mkdir()
    for lang,body in [("EN",en),("TA",ta)]:
        im=canvas(topic,body,"FOREX EDUCATION")
        im.save(folder/f"post_{lang}.png")
        (folder/f"caption_{lang}.txt").write_text(f"{topic}\n\n{body}\n\nSave this for your trading journal. Follow @VFXFOREX for practical Forex education.\n\n#ForexEducation #TradingPsychology #RiskManagement #VFXForex",encoding="utf-8")
    script_en=f"Here is one Forex concept to understand: {topic}. {en} Remember, trading involves risk. Follow VFX Forex for more educational content."
    script_ta=f"இன்றைய Forex பாடம்: {topic}. {ta} Trading-ல் risk எப்போதும் உள்ளது. மேலும் கல்வி சார்ந்த தகவல்களுக்கு VFX Forex-ஐ follow செய்யுங்கள்."
    for lang,body in [("EN",en),("TA",ta)]:
        (folder/f"script_{lang}.txt").write_text(script_en if lang=="EN" else script_ta,encoding="utf-8")
    (folder/"review_notes.txt").write_text("Review all educational statements before publishing. No live market data or trade recommendation is included.\n",encoding="utf-8")
    captions.append((topic,en,ta,script_en,script_ta))
# Carousel, 5 slides, first topic
for i,(topic,en,ta,_,_) in enumerate(captions[:1],1):
    car=pack/"06_CAROUSEL"; car.mkdir(exist_ok=True)
    slides=[("THE VFX FOREX GUIDE",topic),("THE CONCEPT",en),("தமிழில் புரிந்துகொள்வோம்",ta),("REMEMBER","A concept is not a trading signal. Build a plan and manage risk."),("SAVE & SHARE","Follow @VFXFOREX for practical Forex education.")]
    for n,(h,b) in enumerate(slides,1): canvas(h,b,f"CAROUSEL • SLIDE {n}/5").save(car/f"slide_{n:02d}.png")
# 2 reels with actual synthesized narration (English and Tamil)
reel_dir=pack/"07_REELS"; reel_dir.mkdir(exist_ok=True)
for idx,(topic,en,ta,script_en,script_ta) in enumerate([captions[0],captions[1]],1):
    lang="TA" if idx==1 else "EN"; script=script_ta if lang=="TA" else script_en
    vid=make_reel(topic,script,lang,idx)
    import shutil
    shutil.copy2(vid,reel_dir/f"VFX_REEL_{lang}_{idx}.mp4")
    shutil.copy2(vid.parent/"voice.mp3",reel_dir/f"VOICEOVER_{lang}_{idx}.mp3")
    shutil.copy2(vid.parent/"voiceover_script.txt",reel_dir/f"SCRIPT_{lang}_{idx}.txt")
# Three story graphics
story=pack/"08_STORIES"; story.mkdir()
for n,(head,body) in enumerate([("QUICK FOREX TIP","Define your risk before planning a trade."),("KNOW YOUR RISK","Leverage can magnify losses as well as gains."),("YOUR TURN","What topic should VFX explain next?")],1):
    im=Image.new("RGB",(1080,1920),NAVY); d=ImageDraw.Draw(im); d.text((70,100),"VFX FOREX",font=font(48,True),fill=GOLD); d.text((70,560),head,font=font(62,True),fill=GREEN); y=700
    for line in wrap(d,body,font(48),900): d.text((70,y),line,font=font(48),fill=WHITE); y+=70
    d.text((70,1750),"@VFXFOREX",font=font(32,True),fill=GOLD); im.save(story/f"story_{n:02d}.png")
(pack/"PUBLISHING_CHECKLIST.txt").write_text("Review spelling, translation, audio, claims and visual output before publishing. Never publish generated claims without fact-checking. Education only; not financial advice. Do not upload internal review notes.\n",encoding="utf-8")
ledger["topics"]=(ledger["topics"]+[x[0] for x in topics[:5]])[-500:]
LEDGER.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding="utf-8")
zip_path=OUT/f"VFX_FOREX_DAILY_{TODAY}.zip"
with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as z:
    for f in pack.rglob("*"):
        if f.is_file(): z.write(f,f.relative_to(pack))
print("Created",zip_path,"size",zip_path.stat().st_size)
