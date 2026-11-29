"""Monta os 3 reels verticais (1080x1920) com a voz da VSL. Uso: python reels.py"""
import subprocess, os, sys

FF = r"D:\ffmpeg-2026-11-26-git-17de9f8597-full_build\bin\ffmpeg.exe"
VSL = r"D:\Users\felip\Documents\LowTicket\Doce No Lucro\VSL"
HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "png")
TMP = os.path.join(HERE, "tmp"); os.makedirs(TMP, exist_ok=True)
OUTDIR = r"D:\Users\felip\Documents\LowTicket\Doce No Lucro\CRIATIVOS EM VÍDEOS"; os.makedirs(OUTDIR, exist_ok=True)
NARR = os.path.join(VSL, "v2", "narracao-final.mp3")
REC1 = os.path.join(VSL, "ScreenRecording_11-29-2026 02-18-38_1.MP4")
REC2 = os.path.join(VSL, "ScreenRecording_11-29-2026 02-20-48_1.MP4")
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30", "-threads", "2"]

def run(args):
    r = subprocess.run([FF, "-v", "error", "-y", *args], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-800:])

def slide(name, dur, out):
    vf = f"scale=1350:2400,zoompan=z='1+0.04*on/{int(dur*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,fade=in:st=0:d=0.2"
    run(["-loop", "1", "-framerate", "30", "-t", f"{dur}", "-i", os.path.join(PNG, name + ".png"), "-vf", vf, *ENC, "-t", f"{dur}", out])

def pov(rec, ss, speed, dur, out):
    fc = (f"[1:v]crop=1170:2119:0:140,setpts=(PTS-STARTPTS)/{speed},fps=30,scale=740:1340[v];"
          f"[0:v][v]overlay=170:420,format=yuv420p,fade=in:st=0:d=0.2[o]")
    run(["-loop", "1", "-framerate", "30", "-i", os.path.join(PNG, "r2.png"), "-ss", f"{ss}", "-i", rec,
         "-filter_complex", fc, "-map", "[o]", "-an", *ENC, "-t", f"{dur}", out])

ONLY = sys.argv[1:]  # ex.: python reels.py reel3-noticia-oferta

def reel(name, parts, audio_cuts):
    if ONLY and name not in ONLY: return
    files = []
    for i, p in enumerate(parts):
        out = os.path.join(TMP, f"{name}_{i:02d}.mp4"); files.append(out)
        if p[0] == "slide": slide(p[1], p[2], out)
        else: pov(*p[1:], out)
    lst = os.path.join(TMP, f"{name}.txt")
    with open(lst, "w", encoding="utf-8") as f: f.writelines(f"file '{x}'\n" for x in files)
    # áudio: trechos da narração + silêncio no cartão final
    inputs, labels = [], []
    for j, (a, b) in enumerate(audio_cuts):
        inputs += ["-ss", f"{a}", "-to", f"{b}", "-i", NARR]; labels.append(f"[{j + 1}:a]")
    total = sum(p[2] if p[0] == "slide" else p[4] for p in parts)
    fc = "".join(labels) + f"concat=n={len(labels)}:v=0:a=1,apad,atrim=0:{total}[a]"
    out = os.path.join(OUTDIR, f"{name}.mp4")
    run(["-f", "concat", "-safe", "0", "-i", lst, *inputs, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total}", out])
    print("ok", out, round(total, 1), "s")

# Reel 1 · "A conta que ninguém faz" (gancho + conta) — formato telas com legenda grande
reel("reel1-conta-real", [
    ("slide", "r1a", 4.13), ("slide", "r1b", 4.19), ("slide", "r1c", 7.50),
    ("slide", "r1d", 4.00), ("slide", "r1e", 6.50), ("slide", "r1f", 7.23), ("slide", "rend", 3.0)],
    [(0, 33.55)])
# Reel 2 · POV com o app na tela
reel("reel2-pov-app", [
    ("pov", REC1, 0.5, 0.85, 18.97), ("pov", REC2, 0.5, 2.2, 10.43), ("slide", "rend", 3.0)],
    [(47.48, 76.88)])
# Reel 3 · Notícia (prova 3%) + oferta + garantia
reel("reel3-noticia-oferta", [
    ("slide", "r1b", 8.32), ("slide", "r3a", 9.73), ("slide", "r3b", 11.29), ("slide", "r3c", 9.12)],
    [(0, 8.32), (33.55, 43.28), (94.97, 115.38)])
