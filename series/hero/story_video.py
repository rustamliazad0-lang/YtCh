#!/usr/bin/env python3
"""Движок роликов новых историй: тайминг по слогам (пока нет голоса), субтитры, переходы, параллельный рендер.
Сцена: f(t, u, b) -> полный SVG 1080x1920. b = [имя, начало, конец, опции, куски[[t0, t1, текст]]]."""
import json, math, os, subprocess, sys
from story_common import cap, hud, FONT, RENDER

FPS = 30
VOW = "аеёиоуыэюяАЕЁИОУЫЭЮЯ"


def syl(s):
    return max(1, sum(ch in VOW for ch in s))


def timeline(beats, rate=0.19, lead=0.15, tail=2.6):
    t = lead; tl = []
    for i, (name, text, opt) in enumerate(beats):
        cs = []; b0 = 0.0 if i == 0 else t
        for c in [c.strip() for c in text.split("/")]:
            d = 0.22 + syl(c.replace("*", "")) * rate
            cs.append([t, t + d, c])
            end = c.replace("*", "").rstrip("»").rstrip()
            t += d + (0.42 if end.endswith((".", "?", "!")) else 0.18 if end.endswith((",", ":")) else 0.08)
            t += opt.get("pause", 0) if c is text.split("/")[-1] else 0
        tl.append([name, b0, t, opt, cs])
    for i in range(len(tl) - 1):
        tl[i][2] = tl[i + 1][1]
    tl[-1][2] = t + tail
    for b in tl:   # кусок держится до начала следующего
        for k in range(len(b[4]) - 1):
            b[4][k][1] = b[4][k + 1][0]
    return tl, tl[-1][2]


def beat_at(tl, t):
    for b in tl:
        if t < b[2]:
            return b
    return tl[-1]


def chunk_i(t, b):
    k = 0
    for i, c in enumerate(b[4]):
        if t >= c[0]:
            k = i
    return k


def ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def cam(body, z=1.0, dx=0.0, dy=0.0, rot=0.0, cx=540, cy=960):
    return f'<g transform="translate({cx + dx:.1f} {cy + dy:.1f}) rotate({rot:.2f}) scale({z:.4f}) translate({-cx} {-cy})">{body}</g>'


def caption(t, tl, y=1400):
    for b in tl:
        for c0, c1, p in b[4]:
            if c0 <= t < c1:
                k = min(1.0, (t - c0) / 0.12); sc = 0.88 + 0.12 * k
                y_ = b[3].get("cap_y", y)
                who = ""
                if ": " in p[:14]:   # реплика героя: «Имя: текст» -> плашка с именем над строкой
                    nm, p = p.split(": ", 1)
                    who = (f'<rect x="{540 - 18 * len(nm) - 30}" y="{y_ - 150}" width="{36 * len(nm) + 60}" height="58" rx="29" fill="#ffcf4a"/>'
                           f'<text x="540" y="{y_ - 109}" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="38" fill="#1a1612">{nm}</text>')
                return f'<g opacity="{k:.2f}" transform="translate(540 {y_}) scale({sc:.3f}) translate(-540 {-y_})">{who}{cap(p, y_, 80)}</g>'
    return ""


def assemble(t, tl, scenes, title=None):
    b = beat_at(tl, t); u = max(0.0, min(1.0, (t - b[1]) / max(0.01, b[2] - b[1])))
    sv = scenes[b[0]](t, u, b)
    over = caption(t, tl)
    if b[3].get("hud"):
        h = b[3]["hud"]; over += hud(*h) if isinstance(h, tuple) else hud(h)
    total = tl[-1][2]
    if title and t > total - 2.2:   # карточка названия в конце
        a = ss((t - (total - 2.2)) / 0.5)
        over = (f'<rect width="1080" height="1920" fill="#0b0a10" opacity="{a * .92:.2f}"/>'
                f'<g opacity="{a:.2f}"><text x="540" y="930" text-anchor="middle" font-family="{FONT}" font-weight="900" font-size="66" fill="#ffd596" letter-spacing="2">{title}</text>'
                f'<line x1="380" y1="980" x2="700" y2="980" stroke="#ffd596" stroke-width="4"/></g>')
    i = sv.rfind("</svg>"); sv = sv[:i] + over + sv[i:]
    # переход: короткий горизонтальный смаз на стыке сцен (не на первой)
    for bb in tl[1:]:
        d = t - bb[1]
        if -0.1 < d < 0.12:
            a = 1 - abs(d) / 0.12
            sv = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><filter id="wb" x="-30%" y="-5%" width="160%" height="110%">'
                  f'<feGaussianBlur stdDeviation="{50 * a:.0f} 0" edgeMode="duplicate"/></filter></defs><rect width="1080" height="1920" fill="#111"/>'
                  f'<g filter="url(#wb)" transform="translate({540 - (1 if d < 0 else -1) * 160 * a:.0f} 960) scale({1 + .25 * a:.3f}) translate(-540 -960)">{sv}</g></svg>')
    return sv


def render_seg(a, b_, out, frame_fn):
    pr = subprocess.Popen(["node", RENDER, out, str(FPS), "1"], stdin=subprocess.PIPE)
    k0, k1 = int(round(a * FPS)), int(round(b_ * FPS))
    for k in range(k0, k1):
        pr.stdin.write((json.dumps({"i": k - k0, "svg": frame_fn(k / FPS)}) + "\n").encode())
        if k % 90 == 0:
            print(f"{out}: {k}/{k1}", flush=True)
    pr.stdin.close(); pr.wait()


def main(script, tl, total, frame_fn, out, outdir):
    if "--seg" in sys.argv:
        i = sys.argv.index("--seg"); a, b_ = [float(x) for x in sys.argv[i + 1].split(",")]
        render_seg(a, b_, sys.argv[i + 2], frame_fn); return
    if "--tl" in sys.argv:
        for b in tl:
            print(f"{b[1]:6.2f}-{b[2]:6.2f} {b[0]:8s} " + " | ".join(f"{c[0]:.1f} {c[2]}" for c in b[4]))
        print("TOTAL", round(total, 1)); return
    if "--frames" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]; fs = []
        os.makedirs(outdir, exist_ok=True)
        for tt in ts:
            fn = os.path.join(outdir, f"v_{tt:06.2f}.svg"); open(fn, "w").write(frame_fn(tt)); fs.append(fn)
        subprocess.run(["node", RENDER, "--png", *fs], check=True); return
    n = 3; cuts = [total * k / n for k in range(n + 1)]; segs = []; procs = []
    for k in range(n):
        fn = out.replace(".mp4", f"_seg{k}.mp4"); segs.append(fn)
        procs.append(subprocess.Popen([sys.executable, script, "--seg", f"{cuts[k]},{cuts[k + 1]}", fn]))
    for p in procs:
        p.wait()
    lst = out.replace(".mp4", "_list.txt"); open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    tmp = out.replace(".mp4", "_v.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", tmp], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{total:.2f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in segs + [tmp, lst]:
        os.remove(s)
    print(out, round(total, 1))
