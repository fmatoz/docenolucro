"""Monta a VSL v2: telas (png) + gravações do app + narração. Uso: python montar.py"""
import subprocess, os, sys

FF = r"D:\ffmpeg-2026-11-26-git-17de9f8597-full_build\bin\ffmpeg.exe"
VSL = r"D:\Users\felip\Documents\LowTicket\Doce No Lucro\VSL"
HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "png")
TMP = os.path.join(HERE, "tmp"); os.makedirs(TMP, exist_ok=True)
REC = {
    1: os.path.join(VSL, "ScreenRecording_11-29-2026 02-18-38_1.MP4"),  # receita
    2: os.path.join(VSL, "ScreenRecording_11-29-2026 02-20-48_1.MP4"),  # encomenda
    3: os.path.join(VSL, "ScreenRecording_11-29-2026 02-25-02_1.MP4"),  # bônus
    4: os.path.join(VSL, "ScreenRecording_11-29-2026 02-26-35_1.MP4"),  # abrindo o app
}
NARR = os.path.join(VSL, "v2", "narracao-final.mp3")
OUT = os.path.join(VSL, "v2", "VSL-v2.mp4")

# (tela, duração, gravação, início na gravação, velocidade, fade)
T = [
    ("s1a", 4.13, None), ("s1b", 4.19, None),
    ("s2", 7.50, None),
    ("s3a", 4.00, None), ("s3b", 6.50, None), ("s3c", 7.23, None),
    ("s4", 9.73, None),
    ("s5a", 4.20, (4, 1.6, 1.0)),
    ("s5", 6.10, (1, 1.0, 1.0)), ("s5b", 4.50, (1, 7.1, 1.0)), ("s5c", 2.60, (1, 11.6, 1.0)),
    ("s5d", 5.77, None),
    ("s6", 10.43, (2, 0.5, 2.2)),
    ("s7a", 9.00, (3, 0.5, 1.44)),
    ("s7b", 9.09, None),
    ("s8", 11.29, None),
    ("s9", 9.12, None),
]
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", "-threads", "2"]

def run(args):
    r = subprocess.run([FF, "-v", "error", "-y", *args], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-800:])

parts = []
for i, (tela, dur, rec) in enumerate(T):
    out = os.path.join(TMP, f"{i:02d}_{tela}.mp4"); parts.append(out)
    png = os.path.join(PNG, tela + ".png")
    fade = "" if (rec and rec[0] == 1 and tela != "s5") else ",fade=in:st=0:d=0.25"
    if rec is None:
        # leve zoom (Ken Burns) para a tela não ficar parada
        vf = f"scale=1920:1080,zoompan=z='1+0.05*on/{int(dur*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1280x720:fps=30{fade}"
        run(["-loop", "1", "-framerate", "30", "-t", f"{dur}", "-i", png, "-vf", vf, *ENC, "-t", f"{dur}", out])
    else:
        n, ss, speed = rec
        fc = (f"[1:v]crop=1170:2392:0:140,setpts=(PTS-STARTPTS)/{speed},fps=30,scale=284:-2[v];"
              f"[0:v][v]overlay=158:69:shortest=0,format=yuv420p{fade}[o]")
        run(["-loop", "1", "-framerate", "30", "-i", png, "-ss", f"{ss}", "-i", REC[n],
             "-filter_complex", fc, "-map", "[o]", "-an", *ENC, "-t", f"{dur}", out])
    print("ok", tela, dur)

lst = os.path.join(TMP, "lista.txt")
with open(lst, "w", encoding="utf-8") as f:
    f.writelines(f"file '{p}'\n" for p in parts)
run(["-f", "concat", "-safe", "0", "-i", lst, "-i", NARR, "-map", "0:v", "-map", "1:a",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT])
print("VSL:", OUT)
