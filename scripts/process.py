# Drive inbox -> Urdu subtitles line by line -> burned-in MP4 (+ optional brand and credit text)
import os, sys, glob, subprocess, json, math
from faster_whisper import WhisperModel

IN_DIR = "in"
OUT_DIR = "out"
BRAND = os.environ.get("BRAND_TEXT", "").strip()      # top-left, whole video
CREDIT = os.environ.get("CREDIT_TEXT", "").strip()    # bottom-right, whole video
FONT = os.environ.get("SUB_FONT", "Noto Nastaliq Urdu")
MODEL = os.environ.get("WHISPER_MODEL", "small")

def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                   "-show_entries", "stream=width,height:format=duration",
                                   "-of", "json", path])
    d = json.loads(out)
    return int(d["streams"][0]["width"]), int(d["streams"][0]["height"]), float(d["format"]["duration"])

def ts(sec):
    h = int(sec // 3600); m = int(sec % 3600 // 60); s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def ass_escape(text):
    return text.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ").strip()

def make_ass(path, w, h, lines, duration):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Line,{FONT},{int(h*0.032)},&H00FFFFFF,&H000000FF,&H00000000,&H99000000,0,0,0,0,100,100,0,0,3,8,0,2,{int(w*0.08)},{int(w*0.08)},{int(h*0.07)},1
Style: Brand,{FONT},{int(h*0.03)},&H0000D7FF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,1,7,{int(w*0.04)},0,{int(h*0.04)},1
Style: Credit,{FONT},{int(h*0.022)},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,3,4,0,3,0,{int(w*0.04)},{int(h*0.03)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    if BRAND:
        ev.append(f"Dialogue: 0,{ts(0)},{ts(duration)},Brand,,0,0,0,,{ass_escape(BRAND)}")
    if CREDIT:
        ev.append(f"Dialogue: 0,{ts(0)},{ts(duration)},Credit,,0,0,0,,{ass_escape(CREDIT)}")
    for start, end, text in lines:
        end = min(max(end, start + 0.6), duration)
        ev.append(f"Dialogue: 1,{ts(start)},{ts(end)},Line,,0,0,0,,{ass_escape(text)}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    files = sorted(glob.glob(os.path.join(IN_DIR, "*.mp4")))
    if not files:
        print("no videos in inbox"); return
    model = WhisperModel(MODEL, device="cpu", compute_type="int8")
    for src in files:
        base = os.path.splitext(os.path.basename(src))[0]
        print("processing", base, flush=True)
        w, h, dur = probe(src)
        segs, _ = model.transcribe(src, language="ur", vad_filter=True, beam_size=5)
        lines = []
        for s in segs:
            text = s.text.strip()
            if text:
                lines.append((s.start, s.end, text))
        if not lines:
            print("no speech found in", base); continue
        ass = os.path.join(OUT_DIR, base + ".ass")
        make_ass(ass, w, h, lines, dur)
        out = os.path.join(OUT_DIR, base + "-subtitled.mp4")
        subprocess.check_call(["ffmpeg", "-y", "-i", src,
            "-vf", f"ass={ass}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out])
        print("done", out, flush=True)

if __name__ == "__main__":
    main()
