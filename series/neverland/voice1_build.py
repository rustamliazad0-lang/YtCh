"""Голос владельца для Neverland 1: video/voice-1-narr.mp3 (рассказчик) + video/voice-1-words.json (распознанные слова).
Считает начало и конец каждой фразы сценария по словам, вставляет голоса существ (video/voice-1-demons.mp3, если есть)
после «Они говорят о вкусе» и пишет video/voice-1.mp3 и video/voice-1-times.json (ключ abs). Запуск: python3 voice1_build.py"""
import os, re, json, difflib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "video")
NUMW = {"12": "двенадцатого", "38": "тридцатьвосемь", "11": "одиннадцати", "300": "триста"}
DEM_LINES = [(0.0, 2.62, "«Свежая. / Но не из лучших».") , (3.14, 7.42, "«Лучших здесь / растят отдельно. / Трое, / у всех высшие баллы»."),
             (8.02, 9.1, "«И долго / их ждать?»"), (9.56, 13.38, "«Пусть подрастут. / Такие попадают на стол / раз в несколько лет».")]
norm = lambda s: re.sub(r"[^а-яa-z]", "", s.lower().replace("ё", "е"))


def sentences():
    import ep1  # noqa: только список фраз
    out = []
    for name, b0, b1, opt, cs in ep1.TL_RAW:
        grp = []
        for c in cs:
            grp.append(c[2].replace("*", ""))
            if re.search(r"[.!?…]$", grp[-1]) or c is cs[-1]:
                out.append(" ".join(grp)); grp = []
    return out


def dur(fn):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fn]))


def main():
    W = json.load(open(os.path.join(V, "voice-1-words.json")))
    asr, own = "", []
    for i, (a, b, w) in enumerate(W):
        n = norm(NUMW.get(w.strip(".,?!:«»-"), w)); asr += n; own += [i] * len(n)
    S = sentences(); scr, pos = "", []
    for s in S:
        pos.append(len(scr)); scr += norm(s)
    m = [None] * len(scr)
    for bl in difflib.SequenceMatcher(None, scr, asr, autojunk=False).get_matching_blocks():
        for k in range(bl.size):
            m[bl.a + k] = own[bl.b + k]
    def word_at(c0, c1, first):
        rng = range(c0, c1) if first else range(c1 - 1, c0 - 1, -1)
        for c in rng:   # две буквы подряд из одного слова: одиночная буква могла прилипнуть к соседнему слову
            d = c + 1 if first else c - 1
            if m[c] is not None and c0 <= d < c1 and m[d] == m[c]:
                return m[c]
        return next(m[c] for c in rng if m[c] is not None)
    dem = os.path.join(V, "voice-1-demons.mp3"); gap = dur(dem) / .85 + .6 if os.path.exists(dem) else 0.0
    narr = os.path.join(V, "voice-1-narr.mp3"); abs_ = {}; cut = None; shift = 0.0
    for i, s in enumerate(S):
        c1 = pos[i + 1] if i + 1 < len(S) else len(scr)
        a, b = word_at(pos[i], c1, True), word_at(pos[i], c1, False)
        abs_[s] = [W[a][0] + shift, W[b][1] + shift]
        if s == "Они говорят о вкусе.":
            cut = W[b][1] + .15; abs_[s][1] = cut; shift = gap
    lines = []   # реплики существ субтитрами: начало и конец каждой (запись ниже по тону, поэтому / .85)
    for a, b, txt in (DEM_LINES if gap else []):
        lines.append([cut + .3 + a / .85, cut + .3 + b / .85, txt])
    json.dump({"abs": abs_, "dem": gap, "t_dem": cut, "dem_lines": lines}, open(os.path.join(V, "voice-1-times.json"), "w"), ensure_ascii=False, indent=0)
    out = os.path.join(V, "voice-1.mp3")
    if gap:
        fc = (f"[0:a]aresample=44100,aformat=channel_layouts=mono,asplit[n0][n1];[n0]atrim=0:{cut:.3f},asetpts=N/SR/TB[a0];[n1]atrim={cut:.3f},asetpts=N/SR/TB[a1];"
              f"[1:a]aresample=44100,asetrate=44100*0.85,aresample=44100,volume=1.4,aformat=channel_layouts=mono,adelay=300,apad=pad_dur=0.3[d];[a0][d][a1]concat=n=3:v=0:a=1[o]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", narr, "-i", dem, "-filter_complex", fc, "-map", "[o]", "-ac", "1", "-b:a", "160k", out], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", narr, "-c", "copy", out], check=True)
    print(len(S), "фраз, существа:", round(gap, 2), "с ->", out)


if __name__ == "__main__":
    main()
