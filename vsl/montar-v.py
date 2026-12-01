"""Monta a VSL vertical (1080x1920) usando os tempos de tempos.json.
Ajuste os tempos no editor.html (ou à mão no tempos.json) e rode: python montar-v.py
Se houver um tempos.json mais novo na pasta Downloads (salvo pelo editor), ele é usado."""
import subprocess, os, sys, json, shutil
FF = r"D:\ffmpeg-2026-11-26-git-17de9f8597-full_build\bin\ffmpeg.exe"
VSL = r"D:\Users\felip\Documents\LowTicket\Doce No Lucro\VSL"
HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "png-v")
TMP = os.path.join(HERE, "tmp-v"); os.makedirs(TMP, exist_ok=True)
REC = {1: "ScreenRecording_11-29-2026 02-18-38_1.MP4", 2: "ScreenRecording_11-29-2026 02-20-48_1.MP4",
       3: "ScreenRecording_11-29-2026 02-25-02_1.MP4", 4: "ScreenRecording_11-29-2026 02-26-35_1.MP4"}
# tela -> (gravação, segundo inicial na gravação, velocidade)
GRAV = {"s5a": (4, 1.6, 1.0), "s5": (1, 1.0, 1.0), "s5b": (1, 7.1, 1.0), "s5c": (1, 11.6, 1.0),
        "s6": (2, 0.5, 2.2), "s7a": (3, 0.5, 1.44)}
NARR = os.path.join(VSL, "v3", "narracao-criamos.mp3")
OUT = os.path.join(VSL, "v3", "VSL-vertical.mp4"); os.makedirs(os.path.dirname(OUT), exist_ok=True)
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30", "-threads", "2"]

J = os.path.join(HERE, "tempos.json")
dl = os.path.join(os.path.expanduser("~"), "Downloads", "tempos.json")
if os.path.exists(dl) and os.path.getmtime(dl) > os.path.getmtime(J):
    shutil.copy(dl, J); print("usando tempos do editor (Downloads)")
cfg = json.load(open(J, encoding="utf-8")); T = cfg["telas"]
open(os.path.join(HERE, "tempos.js"), "w", encoding="utf-8").write("window.TEMPOS = " + json.dumps(cfg, ensure_ascii=False) + ";")

def run(a):
    r = subprocess.run([FF, "-v", "error", "-y", *a], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-800:])

parts = []
for i, t in enumerate(T):
    fim = T[i + 1]["inicio"] if i + 1 < len(T) else cfg["total"] + 0.5
    dur = round(fim - t["inicio"], 3); tela = t["tela"]
    out = os.path.join(TMP, f"{i:02d}_{tela}.mp4"); parts.append(out)
    png = os.path.join(PNG, tela + ".png")
    fade = "" if tela in ("s5b", "s5c") else ",fade=in:st=0:d=0.2"
    if tela not in GRAV:
        vf = f"scale=1350:2400,zoompan=z='1+0.04*on/{int(dur*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30{fade}"
        run(["-loop", "1", "-framerate", "30", "-t", f"{dur}", "-i", png, "-vf", vf, *ENC, "-t", f"{dur}", out])
    else:
        n, ss, sp = GRAV[tela]
        # tela do celular encaixada na moldura (608x1238, cantos arredondados pela máscara)
        fc = (f"[1:v]crop=1170:2382:0:140,setpts=(PTS-STARTPTS)/{sp},fps=30,scale=608:1238,format=rgba[v];"
              f"[2:v]format=gray,scale=608:1238[m];[v][m]alphamerge[va];"
              f"[0:v][va]overlay=236:606,format=yuv420p{fade}[o]")
        run(["-loop", "1", "-framerate", "30", "-i", png, "-ss", f"{ss}", "-i", os.path.join(VSL, REC[n]),
             "-loop", "1", "-i", os.path.join(PNG, "mask.png"), "-filter_complex", fc, "-map", "[o]", "-an", *ENC, "-t", f"{dur}", out])
    print("ok", tela, dur)
lst = os.path.join(TMP, "lista.txt")
open(lst, "w", encoding="utf-8").writelines(f"file '{p}'\n" for p in parts)
run(["-f", "concat", "-safe", "0", "-i", lst, "-i", NARR, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
     "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT])
print("VSL:", OUT)
