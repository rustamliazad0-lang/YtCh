#!/usr/bin/env python3
"""Остров 3 «Ночь в джунглях: чей это лагерь». python3 o3.py [--tl | --frames t1,t2]

python3 p4.py --tl                 -> тайминг фраз
python3 p4.py --frames 2,10.5      -> кадры в illus_out/p4_*.png (проверка)
python3 p4.py --seg 0,40 out.mp4   -> кусок видео без звука (для параллельного рендера)
python3 p4.py                      -> video/bunker-P4-youtube-1440p.mp4 и -tiktok-1080p.mp4
"""
import os, sys, json, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bunker"))
from o3core import *  # noqa
from o3core import TL, TOTAL, FPS, SCALE, HERE, OUT, VOICE, beat_at, u_of, hud, caption, wrap
from o3_scenes import SCENES, overlays_for, CUT_FX  # noqa: E402


def frame(t):
    b = beat_at(t); name = b[0]; u = u_of(t, b)
    inner, roll, zoom = SCENES[name](t, b, u)
    over = overlays_for(t, b) + hud(t, b) + caption(t)
    svg = wrap(inner, t, roll, zoom, over)
    return CUT_FX(svg, t)


def render_seg(a, b_, out):
    pr = subprocess.Popen(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), out, str(FPS), str(SCALE)], stdin=subprocess.PIPE)
    k0, k1 = int(round(a * FPS)), int(round(b_ * FPS))
    for k in range(k0, k1):
        pr.stdin.write((json.dumps({"i": k - k0, "svg": frame(k / FPS)}) + "\n").encode())
        if k % 60 == 0:
            print(f"{out}: кадр {k}/{k1}", flush=True)
    pr.stdin.close(); pr.wait()


def main():
    if "--frames" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]
        fs = []
        for tt in ts:
            fn = os.path.join(HERE, "illus_out", f"{os.path.basename(sys.argv[0])[:2]}_{tt:06.2f}.svg"); open(fn, "w").write(frame(tt)); fs.append(fn)
        subprocess.run(["node", os.path.join(HERE, "..", "bunker", "render_frames.js"), "--png", *fs], check=True)
        return
    if "--seg" in sys.argv:
        i = sys.argv.index("--seg"); a, b_ = [float(x) for x in sys.argv[i + 1].split(",")]
        render_seg(a, b_, sys.argv[i + 2]); return
    if "--tl" in sys.argv:
        for b in TL:
            print(f"{b[1]:6.2f}-{b[2]:6.2f} {b[0]:9s} " + " | ".join(f"{c0:.2f} {p}" for c0, c1, p in b[4]))
        print("TOTAL", round(TOTAL, 2)); return
    # параллельный рендер: 3 куска по границам сцен
    from p_audio import build_sfx
    from o3_scenes import SFX
    cuts = [0.0]
    for k in (1, 2):
        target = TOTAL * k / 3
        cuts.append(min((b[1] for b in TL), key=lambda x: abs(x - target)))
    cuts.append(TOTAL)
    segs = []; procs = []
    for k in range(3):
        fn = os.path.join(HERE, "video", f"_o3_seg{k}.mp4"); segs.append(fn)
        procs.append(subprocess.Popen([sys.executable, __file__, "--seg", f"{cuts[k]},{cuts[k + 1]}", fn]))
    for p_ in procs:
        p_.wait()
    lst = os.path.join(HERE, "video", "_o3_list.txt"); open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    tmp = os.path.join(HERE, "video", "_o3.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", tmp], check=True)
    fx = os.path.join(HERE, "video", "_o3_sfx.wav"); build_sfx(fx, TOTAL, SFX())
    common = ["-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", str(FPS * 2),
              "-x264-params", "aq-mode=3:aq-strength=0.9:deblock=-1,-1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
              "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{TOTAL:.2f}"]
    if os.path.exists(VOICE):
        aud = ["-i", VOICE, "-i", fx]
        af = ["-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad[v];[2:a]volume=1.0[f];[v][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]", "-map", "0:v", "-map", "[a]"]
    else:
        aud = ["-i", fx]; af = ["-map", "0:v", "-map", "1:a"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, *aud, *af, "-crf", "14", "-maxrate", "50M", "-bufsize", "100M", *common, OUT], check=True)
    for s in segs + [tmp, lst]:
        os.remove(s)
    print(OUT, f"{TOTAL:.1f} с")


if __name__ == "__main__":
    main()
