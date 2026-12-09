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
from dataclasses import dataclass

@dataclass
class FontSpec:
    size: int
    bold: bool = False

_LATIN_FONTS={}
_TAMIL_FONTS={}

def font(sz,bold=False):
    return FontSpec(int(sz),bool(bold))

def _load_font(sz,bold=False,tamil=False):
    cache=_TAMIL_FONTS if tamil else _LATIN_FONTS
    key=(int(sz),bool(bold))
    if key in cache: return cache[key]
    if tamil:
        candidates=[
            "/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansTamilUI-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansTamilUI-Regular.ttf",
        ]
    else:
        candidates=[
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        ]
    layout=getattr(ImageFont,"Layout",None)
    engine=layout.RAQM if layout and hasattr(layout,"RAQM") else None
    for path in candidates:
        if Path(path).exists():
            try:
                f=ImageFont.truetype(path,sz,layout_engine=engine) if engine is not None else ImageFont.truetype(path,sz)
                cache[key]=f
                return f
            except Exception:
                pass
    raise RuntimeError("Required font file missing. Install fonts-noto-core, fontconfig and libharfbuzz0b.")

def _is_tamil(ch):
    return "\u0B80" <= ch <= "\u0BFF"

def _segments(text):
    if not text: return []
    out=[]; current=text[0]; tamil=_is_tamil(text[0])
    for ch in text[1:]:
        is_ta=_is_tamil(ch)
        if is_ta==tamil: current+=ch
        else:
            out.append((current,tamil)); current=ch; tamil=is_ta
    out.append((current,tamil))
    return out

def _measure(text,spec):
    return sum(_load_font(spec.size,spec.bold,tamil).getlength(part) for part,tamil in _segments(text))

def draw_text(draw,xy,text,font,fill,**kwargs):
    x,y=xy
    if not isinstance(font,FontSpec):
        draw.text(xy,text,font=font,fill=fill,**kwargs)
        return
    for part,tamil in _segments(str(text)):
        f=_load_font(font.size,font.bold,tamil)
        draw.text((x,y),part,font=f,fill=fill,**kwargs)
        x+=f.getlength(part)

def wrap(draw,txt,f,maxw):
    words=str(txt).split()
    lines=[]; cur=""
    for word in words:
        test=(cur+" "+word).strip()
        if _measure(test,f)<=maxw: cur=test
        else:
            if cur: lines.append(cur)
            if _measure(word,f)>maxw:
                chunk=""
                for ch in word:
                    if _measure(chunk+ch,f)>maxw and chunk:
                        lines.append(chunk); chunk=ch
                    else: chunk+=ch
                cur=chunk
            else: cur=word
    if cur: lines.append(cur)
    return lines
import base64
_ART_CACHE={}

def premium_art(title,body,kind="feed"):
    key=(title,body,kind)
    if key in _ART_CACHE: return _ART_CACHE[key].copy()
    api_key=os.getenv("OPENAI_API_KEY","").strip()
    if not api_key:
        raise RuntimeError("Premium artwork requires OPENAI_API_KEY in GitHub Actions secrets. Refusing to publish old template designs.")
    from openai import OpenAI
    ratio=9/16 if kind in ("story","reel") else 4/5
    prompt=(
        f"Create a premium photorealistic cinematic forex education background artwork, vertical {'9:16' if ratio==9/16 else '4:5'} composition. "
        "Brand palette: deep near-black navy, emerald green luminous accents, metallic gold highlights. "
        "Use realistic 3D candlestick chart elements, elegant dark trading studio atmosphere, subtle world market grid, "
        "premium financial editorial art direction, sophisticated lighting, crisp details, high contrast. "
        "Topic context: "+title+". Visual concept: "+body+". "
        "Place the main 3D visual on the RIGHT half and keep the LEFT upper/middle half clean, dark and uncluttered "
        "for typography overlay. Add no words, no letters, no numbers, no logos, no watermark, no interface screenshots. "
        "Avoid fake trading results, money piles, guaranteed-profit imagery and misleading financial claims."
    )
    client=OpenAI(api_key=api_key)
    result=client.images.generate(model="gpt-image-1",prompt=prompt,size="1024x1536",quality="high")
    raw=base64.b64decode(result.data[0].b64_json)
    art=Image.open(BytesIO(raw)).convert("RGB")
    # Crop to 4:5 while retaining the portrait's central composition.
    target_ratio=ratio
    w,h=art.size
    if w/h>target_ratio:
        nw=int(h*target_ratio); left=(w-nw)//2; art=art.crop((left,0,left+nw,h))
    else:
        nh=int(w/target_ratio); top=max(0,(h-nh)//3); art=art.crop((0,top,w,top+nh))
    art=art.resize((1080,1920) if ratio==9/16 else (1080,1350),Image.Resampling.LANCZOS)
    _ART_CACHE[key]=art
    return art.copy()

def canvas(title,body,tag,idx=1,total=1):
    im=premium_art(title,body,"feed" if "CAROUSEL" not in tag.upper() else "carousel")
    # Add a dark translucent left-side text field so all copy remains readable.
    overlay=Image.new("RGBA",im.size,(0,0,0,0)); od=ImageDraw.Draw(overlay)
    for x in range(0,1080):
        alpha=int(190*(1-x/1080)**1.5)
        od.line((x,0,x,1350),fill=(3,10,18,alpha))
    im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB")
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((26,26,1054,1324),radius=30,outline=GOLD,width=3)
    draw_text(d,(70,55),"VFX",font=font(60,True),fill=GREEN)
    draw_text(d,(215,80),"FOREX  /  EDUCATION",font=font(22,True),fill=GOLD)
    d.line((70,145,1010,145),fill="#8B783F",width=2)
    draw_text(d,(70,195),tag.upper(),font=font(22,True),fill=GREEN)
    y=270
    for line in wrap(d,title,font(58,True),800)[:3]:
        draw_text(d,(70,y),line,font=font(58,True),fill=WHITE); y+=76
    y+=22
    for line in wrap(d,body,font(31),780)[:5]:
        draw_text(d,(70,y),line,font=font(31),fill="#F1F4F8"); y+=52
    d.rounded_rectangle((65,1090,1015,1190),radius=18,fill=(8,17,31),outline=GOLD,width=2)
    draw_text(d,(95,1120),"LEARN THE MARKET  •  RESPECT THE RISK",font=font(22,True),fill=GOLD)
    draw_text(d,(70,1240),"@VFXFOREX  ·  EDUCATIONAL CONTENT ONLY",font=font(18,True),fill=WHITE)
    return im
def generate_voice(text,path,voice="en-US-GuyNeural"):
    async def run():
        import edge_tts
        await edge_tts.Communicate(text,voice).save(str(path))
    asyncio.run(run())
def make_reel(topic,script,lang,idx):
    folder=WORK/f"reel_{idx}"; 
    if folder.exists():
        import shutil
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    audio=folder/"voice.mp3"
    voice="ta-IN-ValluvarNeural" if lang=="TA" else "en-US-GuyNeural"
    generate_voice(script,audio,voice)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],check=True,capture_output=True,text=True)
    duration=max(8.0,float(probe.stdout.strip()))
    # Render at 10fps then encode at 25fps: smooth enough for text/chart motion
    # while keeping the GitHub Actions build efficient.
    fps=10
    frame_count=max(100,int(duration*fps)+10)
    frames=folder/"frames"; frames.mkdir()
    # Split narration into readable subtitle beats; keep the complete spoken script in sync.
    import re as _re
    sentences=[x.strip() for x in _re.split(r"(?<=[.!?。])\\s+",script) if x.strip()]
    if not sentences: sentences=[script]
    # Use up to four scene beats; the final beat is a clear follow CTA.
    beats=sentences[:3]
    if len(sentences)>3: beats=[sentences[0], " ".join(sentences[1:-1]), sentences[-1]]
    beats=[x for x in beats if x]
    cta="Follow VFX FOREX for practical trading education."
    # Allocate subtitle time by phrase length; reserve the CTA for the final 14%.
    weights=[max(1,len(x.split())) for x in beats]
    total_weight=sum(weights) or 1
    cumulative=[]
    acc=0.0
    for weight in weights:
        acc += (weight/total_weight)*0.86
        cumulative.append(acc)
    cumulative.append(1.0)
    beats.append(cta)
    reel_art=premium_art(topic,script,"reel")
    chart_points=[(i,random.Random(1700+i).uniform(0.18,0.82)) for i in range(28)]
    f_head=font(42,True); f_topic=font(55,True); f_sub=font(38,True); f_small=font(24,True)
    for i in range(frame_count):
        t=i/max(1,frame_count-1)
        im=reel_art.copy()
        shade=Image.new("RGBA",im.size,(0,0,0,105))
        im=Image.alpha_composite(im.convert("RGBA"),shade).convert("RGB")
        d=ImageDraw.Draw(im)
        # Header and subtle grid.
        draw_text(d,(64,62),"VFX",font=font(58,True),fill=GREEN)
        draw_text(d,(220,83),"FOREX  /  LEARN THE MARKET",font=f_small,fill=GOLD)
        d.line((64,155,1016,155),fill="#31445B",width=2)
        for gy in range(250,1040,100): d.line((70,gy,1010,gy),fill="#1A2A3D",width=1)
        # Animated candlestick chart reveal with moving price marker.
        chart=(90,270,990,990); left,top,right,bottom=chart
        visible=max(2,min(28,int(2+t*26)))
        for k in range(visible):
            x=left+35+k*31
            y=top+int(chart_points[k][1]*(bottom-top))
            rng=random.Random(400+k)
            body=rng.randint(26,82); drift=rng.randint(-35,35)
            col=GREEN if k%3!=0 else GOLD
            d.line((x,y-48,x,y+52),fill=col,width=4)
            d.rounded_rectangle((x-9,y-body//2,x+9,y+body//2),radius=4,fill=col)
        # Moving highlight line and price marker.
        px=left+35+(visible-1)*31
        py=top+int(chart_points[visible-1][1]*(bottom-top))
        d.ellipse((px-13,py-13,px+13,py+13),fill=WHITE,outline=GREEN,width=4)
        d.rounded_rectangle((left,1020,right,1085),radius=18,fill=PANEL,outline="#35465B",width=2)
        draw_text(d,(left+22,1036),"PRICE ACTION • EDUCATIONAL EXAMPLE",font=f_small,fill=GOLD)
        # Topic card and timed narration captions.
        d.rounded_rectangle((60,1160,1020,1665),radius=30,fill=PANEL,outline="#42556C",width=2)
        for line_no,line in enumerate(wrap(d,topic,f_topic,850)[:2]):
            draw_text(d,(105,1210+line_no*72),line,font=f_topic,fill=WHITE)
        beat_index=next((j for j,boundary in enumerate(cumulative) if t < boundary),len(beats)-1)
        caption=beats[beat_index]
        # Keep each caption compact and legible; Tamil glyphs use Noto Sans Tamil + RAQM.
        lines=wrap(d,caption,f_sub,850)[:3]
        cy=1395
        for line in lines:
            draw_text(d,(105,cy),line,font=f_sub,fill="#D9E2EF")
            cy+=58
        # Progress bar, scene cue, and footer.
        d.rounded_rectangle((70,1720,1010,1736),radius=8,fill="#27384B")
        d.rounded_rectangle((70,1720,70+int(940*t),1736),radius=8,fill=GREEN)
        draw_text(d,(70,1780),"FOLLOW @VFXFOREX",font=f_head,fill=GOLD)
        draw_text(d,(70,1850),"EDUCATIONAL CONTENT ONLY • TRADING INVOLVES RISK",font=font(19,True),fill=MUTED)
        im.save(frames/f"{i:04d}.png",quality=92)
    video=folder/"reel.mp4"
    subprocess.run(["ffmpeg","-y","-framerate",str(fps),"-i",str(frames/"%04d.png"),"-i",str(audio),
                    "-vf","fps=25,scale=1080:1920","-c:v","libx264","-preset","veryfast","-crf","21",
                    "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(video)],
                   check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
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
for topic,en,ta in topics[:5]:
    script_en=f"Here is one Forex concept to understand: {topic}. {en} Remember, trading involves risk. Follow VFX Forex for more educational content."
    script_ta=f"இன்றைய Forex பாடம்: {topic}. {ta} Trading-ல் risk எப்போதும் உள்ளது. மேலும் கல்வி சார்ந்த தகவல்களுக்கு VFX Forex-ஐ follow செய்யுங்கள்."
    captions.append((topic,en,ta,script_en,script_ta))

# Exactly two feed posts per day: one Tamil and one English.
TA_TITLES={
    "Forex spread explained":"Forex Spread என்றால் என்ன?",
    "Why position sizing matters":"Position Size ஏன் முக்கியம்?",
    "Support and resistance basics":"Support மற்றும் Resistance",
    "What a stop loss does":"Stop Loss எப்படி உதவுகிறது?",
    "Trend versus range":"Trend மற்றும் Range",
    "Risk to reward explained":"Risk-to-Reward என்றால் என்ன?",
    "Breakout retest concept":"Breakout Retest என்றால் என்ன?",
    "Trading journal essentials":"Trading Journal ஏன் தேவை?",
    "Leverage and margin":"Leverage மற்றும் Margin",
    "Trading psychology: FOMO":"Trading-ல் FOMO",
}
post_dir=pack/"01_FEED_POSTS"; post_dir.mkdir()
for idx,(topic,en,ta,script_en,script_ta) in enumerate([captions[0],captions[1]],1):
    lang="TA" if idx==1 else "EN"
    title=TA_TITLES.get(topic,topic) if lang=="TA" else topic
    body=ta if lang=="TA" else en
    im=canvas(title,body,"FOREX EDUCATION")
    im.save(post_dir/f"POST_{lang}_{idx}.png")
    cap=f"{title}\n\n{body}\n\nSave this for your trading journal. Follow @VFXFOREX for practical Forex education.\n\n#ForexEducation #TradingPsychology #RiskManagement #VFXForex"
    (post_dir/f"CAPTION_{lang}_{idx}.txt").write_text(cap,encoding="utf-8")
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
# Three bilingual story graphics with distinct engagement purposes.
story=pack/"08_STORIES"; story.mkdir()
story_items=[
    ("QUICK FOREX TIP","Trade plan-க்கு முன் உங்கள் risk-ஐ வரையறுக்கவும்.","QUICK FOREX TIP","Define your risk before planning a trade."),
    ("உங்கள் RISK-ஐ அறியுங்கள்","Leverage லாபத்தையும் இழப்பையும் பெரிதாக்கலாம்.","KNOW YOUR RISK","Leverage can magnify both gains and losses."),
    ("உங்கள் கேள்வி என்ன?","அடுத்ததாக எந்த Forex topic-ஐ விளக்க வேண்டும்?","YOUR TURN","What Forex topic should VFX explain next?"),
]
for n,(ta_head,ta_body,en_head,en_body) in enumerate(story_items,1):
    art=premium_art(ta_head,ta_body,"story")
    im=art.convert("RGBA")
    shade=Image.new("RGBA",im.size,(0,0,0,115)); im=Image.alpha_composite(im,shade).convert("RGB")
    d=ImageDraw.Draw(im)
    draw_text(d,(70,100),"VFX FOREX",font=font(48,True),fill=GOLD)
    d.rounded_rectangle((55,470,1025,1430),radius=32,fill=PANEL,outline=GREEN,width=3)
    draw_text(d,(100,560),ta_head,font=font(54,True),fill=GREEN)
    y=680
    for line in wrap(d,ta_body,font(42),850)[:4]:
        draw_text(d,(100,y),line,font=font(42),fill=WHITE); y+=72
    d.line((100,1000,940,1000),fill=GOLD,width=3)
    draw_text(d,(100,1060),en_head,font=font(38,True),fill=GOLD)
    y=1130
    for line in wrap(d,en_body,font(34),850)[:4]:
        draw_text(d,(100,y),line,font=font(34),fill="#D5DDE8"); y+=58
    draw_text(d,(70,1750),"@VFXFOREX",font=font(32,True),fill=GOLD)
    im.save(story/f"story_{n:02d}.png")
(pack/"PUBLISHING_CHECKLIST.txt").write_text("Review spelling, translation, audio, claims and visual output before publishing. Never publish generated claims without fact-checking. Education only; not financial advice. Do not upload internal review notes.\n",encoding="utf-8")
ledger["topics"]=(ledger["topics"]+[x[0] for x in topics[:5]])[-500:]
LEDGER.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding="utf-8")
zip_path=OUT/f"VFX_FOREX_DAILY_{TODAY}.zip"
with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as z:
    for f in pack.rglob("*"):
        if f.is_file(): z.write(f,f.relative_to(pack))
print("Created",zip_path,"size",zip_path.stat().st_size)

# Rebuild trigger: run the approved premium-artwork pack after repository secrets are configured.
