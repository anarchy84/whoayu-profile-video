#!/usr/bin/env python3
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FPS = 24

def run(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *map(str,args)], check=True)

def probe(path, selector):
    out = subprocess.check_output(["ffprobe","-v","error","-select_streams",selector,
                                   "-show_entries","stream=duration:format=duration","-of","json",str(path)])
    data = json.loads(out)
    if not data.get("streams"):
        raise ValueError(f"missing {selector}: {path}")
    return float(data["streams"][0].get("duration") or data["format"]["duration"])

def stamp(frame):
    ms = round(frame * 1000 / FPS)
    sec, ms = divmod(ms, 1000)
    minute, sec = divmod(sec, 60)
    hour, minute = divmod(minute, 60)
    return f"{hour:02}:{minute:02}:{sec:02},{ms:03}"

def card(path, wh, mode, font, cue, label, missing=None):
    w,h = wh
    im = Image.new("RGBA", wh, (24, 30, 35, 255) if missing else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if missing:
        accent = "#bae3cd"
        d.rectangle((round(w*.15),round(h*.37),round(w*.85),round(h*.37)+4),fill=accent)
        width = round(w*.80)
        size = round(w*.055)
        f = ImageFont.truetype(str(font), size)
        while d.textlength(missing,font=f) > width and size > 16:
            size -= 1
            f = ImageFont.truetype(str(font), size)
        if d.textlength(missing,font=f) > width:
            raise ValueError("placeholder name too long")
        d.text((w//2,round(h*.45)),missing,font=f,fill="white",anchor="mm")
        f=ImageFont.truetype(str(font),round(w*.031))
        d.text((w//2,round(h*.54)),"원본 필요 · 시사본",font=f,fill=accent,anchor="mm")
    if label:
        f = ImageFont.truetype(str(font), round(w*.022 if mode == "long" else w*.030))
        tx,ty = round(w*.055), round(h*(.07 if mode == "long" else .12))
        box = d.textbbox((tx,ty),label,font=f)
        if box[2] > w*.94 or "\n" in label:
            raise ValueError(f"source label too long: {label}")
        d.rounded_rectangle((box[0]-12,box[1]-9,box[2]+12,box[3]+9),radius=9,fill=(16,16,18,212))
        d.text((tx,ty),label,font=f,fill="white")
    if cue:
        f = ImageFont.truetype(str(font), round(w*(.034 if mode == "long" else .050)))
        y_bottom = round(h*(.91 if mode == "long" else .78))
        width_limit = w*(.84 if mode == "long" else .73)
        lines = []
        for para in cue.splitlines():
            line = ""
            for word in para.split():
                candidate = f"{line} {word}".strip()
                if d.textlength(candidate,font=f) <= width_limit:
                    line = candidate
                else:
                    if line: lines.append(line)
                    line = word
                    if d.textlength(line,font=f) > width_limit:
                        raise ValueError(f"caption word too wide: {word}")
            if line: lines.append(line)
        if len(lines)>2:
            raise ValueError(f"split caption into shorter cuts: {cue}")
        dy = round(f.size*1.24)
        for j,line in enumerate(reversed(lines)):
            y=y_bottom-j*dy
            box=d.textbbox((w//2,y),line,anchor="mb",font=f)
            d.rounded_rectangle((box[0]-14,box[1]-8,box[2]+14,box[3]+8),radius=7,fill=(12,12,15,224))
            d.text((w//2,y),line,anchor="mb",font=f,fill="white")
        cue="\n".join(lines)
    im.save(path)
    return cue

def main(manifest):
    missing = [x for x in ("ffmpeg", "ffprobe") if not shutil.which(x)]
    if missing:
        raise SystemExit("Install and add to PATH: " + ", ".join(missing))
    manifest=Path(manifest).resolve()
    base=manifest.parent
    def resolve(p): return (base / p).resolve()
    m=json.loads(manifest.read_text(encoding="utf-8"))
    mode=m["mode"]
    wh={"long":(1280,720),"short":(1080,1920)}[mode]
    w,h=wh
    out=resolve(m["output"])
    srt=out.with_suffix(".srt")
    if out.suffix.lower()!=".mp4" or out.exists() or srt.exists():
        raise ValueError("output must be a new .mp4 path, with no existing matching .srt")
    if not out.parent.is_dir():
        raise ValueError("create the output directory first")
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    candidates = (
        Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"),
        windows / "malgun.ttf",
    )
    font=resolve(m["font"]) if m.get("font") else next((p for p in candidates if p.is_file()), None)
    if font is None or not font.is_file():
        raise ValueError("set font to an installed Korean font")
    deliverable=m.get("deliverable","final")
    if deliverable not in {"review","final"}:
        raise ValueError("deliverable must be review or final")
    gaps=[]
    cues=m["clips"]
    if not cues or cues[0].get("kind")!="actual":
        raise ValueError("first clip must be real moving footage (kind: actual)")
    checked=[]
    source_durations={}
    for c in cues:
        kind=c["kind"]
        if kind not in {"actual","archive_photo","placeholder"}:
            raise ValueError("invalid clip kind")
        if kind=="placeholder":
            if deliverable!="review":
                raise ValueError("placeholder requires deliverable: review")
            if c.get("source") or not c.get("missing","").strip() or "\n" in c["missing"] or not c.get("reason","").strip():
                raise ValueError("placeholder requires one-line missing, reason and no source")
            src=None
        else:
            if not c.get("source_ref","").strip():
                raise ValueError("source clip requires reviewed source_ref")
            src=resolve(c["source"])
            if not src.is_file():
                raise ValueError(f"missing source: {src}")
        start=float(c.get("start",0))
        duration=float(c["duration"])
        if not math.isfinite(start) or not math.isfinite(duration) or start<0 or duration<1/FPS:
            raise ValueError("invalid in-point or duration")
        frames=round(duration*FPS)
        if kind=="actual":
            if src not in source_durations:
                source_durations[src]=probe(src,"v:0")
            if start+frames/FPS > source_durations[src]+0.002:
                raise ValueError(f"source shorter than cut: {src}")
        elif start!=0:
            raise ValueError("archive photos and placeholders must use start=0")
        x,y=[float(c.get(k,0.5)) for k in ("focus_x","focus_y")]
        if not 0<=x<=1 or not 0<=y<=1:
            raise ValueError("focus must be between 0 and 1")
        fit=c.get("fit","cover")
        if fit not in {"cover","contain"}:
            raise ValueError("fit must be cover or contain")
        checked.append((c,src,start,frames,x,y,fit))
    audio=resolve(m["audio"])
    duration=sum(x[3] for x in checked)/FPS
    if probe(audio,"a:0") + 0.05 < duration:
        raise ValueError("audio does not cover the timeline; adjust cuts or deliberately extend the mix")
    audio_stats=subprocess.run(["ffmpeg","-nostdin","-hide_banner","-i",str(audio),"-t",str(duration),"-map","0:a:0","-af","volumedetect","-vn","-f","null","-"],check=True,capture_output=True,text=True).stderr
    peak=re.search(r"max_volume: (-?[0-9.]+) dB",audio_stats)
    if not peak or float(peak.group(1)) < -65:
        raise ValueError("narration is silent; check the selected voice or audio input")
    with tempfile.TemporaryDirectory(prefix=".whoayu-",dir=out.parent) as tmp:
        tmp=Path(tmp)
        offset=0
        subs=[]
        segments=[]
        for i,(c,src,start,frames,x,y,fit) in enumerate(checked):
            png=tmp/f"{i:04}.png"
            placeholder=c["kind"]=="placeholder"
            visible=card(png,wh,mode,font,c.get("caption",""),c.get("label",""),c["missing"] if placeholder else None)
            if placeholder:
                gaps.append(f"cut {i+1} {stamp(offset)}–{stamp(offset+frames)}: {c['missing']} ({c['reason']})")
            if visible:
                subs.append(f"{len(subs)+1}\n{stamp(offset)} --> {stamp(offset+frames)}\n{visible}\n")
            offset+=frames
            clip=tmp/f"{i:04}.mp4"
            segments.append(f"file '{clip.name}'")
            vf=(f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-ow)*{x}:(ih-oh)*{y}"
                if fit=="cover" else f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x141518")
            if placeholder:
                run("-loop","1","-framerate",FPS,"-i",png,"-vf","format=yuv420p,setsar=1",
                    "-frames:v",frames,"-an","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",clip)
            else:
                a=["-loop","1","-framerate",str(FPS),"-i",src] if c["kind"]=="archive_photo" else ["-ss",start,"-i",src]
                run(*a,"-i",png,"-filter_complex_threads","1",
                    "-filter_complex",f"[0:v]{vf},setsar=1,fps={FPS}:eof_action=pass[base];[base][1:v]overlay=format=auto[v]",
                    "-map","[v]","-frames:v",frames,"-an","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",clip)
            actual=probe(clip,"v:0")
            if abs(actual-frames/FPS)>0.5/FPS:
                raise ValueError(f"rendered cut length mismatch at cut {i+1}: {actual}")
        listing=tmp/"concat.txt"
        listing.write_text("\n".join(segments)+"\n",encoding="utf-8")
        result=tmp/"result.mp4"
        run("-f","concat","-safe","1","-i",listing,"-i",audio,"-map","0:v:0","-map","1:a:0",
            "-t",f"{duration:.6f}","-c:v","copy","-c:a","aac","-ar","48000","-b:a","160k","-movflags","+faststart",result)
        run("-xerror","-i",result,"-f","null","-")
        # Exclusive creates prohibit overwriting earlier deliverables.
        with out.open("xb") as f, result.open("rb") as g:
            shutil.copyfileobj(g, f)
        with srt.open("x",encoding="utf-8") as f:
            f.write("\n".join(subs))
    print(f"{out}\n{srt}\n{w}x{h}, {duration:.3f}s · {deliverable}")
    for gap in gaps:
        print(gap)

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python3 render.py manifest.json")
    main(sys.argv[1])
