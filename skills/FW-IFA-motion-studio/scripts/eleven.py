#!/usr/bin/env python3
"""ElevenLabs 配音命令行（官方 API，只用 Python 标准库）。任何视频项目都能用。

密钥（任选其一，脚本不会打印密钥）：
  环境变量 ELEVENLABS_API_KEY
  文件 ~/.config/elevenlabs/key（chmod 600）

声音别名（可选）：~/.config/elevenlabs/voices.json 写全局常用声音；项目里再用 --voices 指一份覆盖。
  {"旁白-Sage": {"voice_id": "...", "model": "eleven_v4", "stability": 0.5, "similarity": 0.75, "tag": "[warm, bright]"}}
  --voice 可以填 voice_id、别名、或预置声音的名字（Sarah、Brian……）。

命令：
  check                                   套餐、额度、可用模型与计费系数
  voices [关键词] [--library] [--lang zh] [--gender female]
                                          搜声音：默认搜自己账号；--library 搜社区声音库
  say <声音> "文字" [-o out.mp3] [--srt] [--model eleven_v4] [--stability 0.5] [--similarity 0.75] [--speed 1.0]
  batch <台本> -o <目录> [--voices map.json] [--voice 默认声音] [--suffix _el] [--only ID,ID] [--force] [--stitch] [--srt]
                                          台本：.json（[{id, voice, text}]）／.csv（id,voice,text）／.txt（一行一句，可写「声音|文字」）
  srt <xx.align.json> [-o xx.srt] [--max 17]
                                          用逐字时间戳切字幕

每句产物：<id><suffix>.mp3 ＋ <id><suffix>.align.json（逐字起止秒、request-id、模型、声音、字符消耗）
batch 结束另写 <目录>/manifest.json（每句时长与文件名），可直接喂给剪辑清单。
"""
import base64, csv, hashlib, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

API = os.environ.get("ELEVENLABS_API_BASE", "https://api.elevenlabs.io")
CONF = os.path.expanduser("~/.config/elevenlabs")
FMT = "mp3_44100_128"     # 所有档都能用；44.1k wav/pcm 要 Pro 档，mp3 192k 要 Creator 档
CJK = re.compile(r"[㐀-鿿]")
PUNCT = "，。；：？、！“”‘’（）《》…—,.;:?!\"' "


# ── 基础 ──────────────────────────────────────────────
def key():
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not k and os.path.exists(os.path.join(CONF, "key")): k = open(os.path.join(CONF, "key")).read().strip()
    if not k: sys.exit("没有找到密钥：export ELEVENLABS_API_KEY=…，或写进 ~/.config/elevenlabs/key 并 chmod 600")
    return k


def call(method, path, body=None, query=None, auth=True, tries=4):
    url = API + path + ("?" + urllib.parse.urlencode(query, doseq=True) if query else "")
    data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    for n in range(tries):
        h = {"Content-Type": "application/json", "Accept": "application/json"}
        if auth: h["xi-api-key"] = key()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=180) as r:
                return json.loads(r.read()), {k.lower(): v for k, v in r.headers.items()}
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:600]
            if e.code in (429, 500, 502, 503, 504) and n < tries - 1: time.sleep(3 * 2 ** n); continue
            raise RuntimeError(f"HTTP {e.code} {path}: {msg}") from None
        except urllib.error.URLError as e:
            if n < tries - 1: time.sleep(3 * 2 ** n); continue
            raise RuntimeError(f"网络错误 {path}: {e.reason}") from None


def load_voices(extra=None):
    v = {}
    g = os.path.join(CONF, "voices.json")
    if os.path.exists(g): v.update(json.load(open(g)))
    if extra: v.update(json.load(open(extra)))
    return {k: x for k, x in v.items() if not k.startswith("_")}


_premade = None
def resolve(name, voices):
    """声音 → 参数字典。接受别名 / voice_id / 预置声音名"""
    global _premade
    if name in voices: return dict(voices[name])
    if re.fullmatch(r"[A-Za-z0-9]{20}", name): return {"voice_id": name}
    if _premade is None:
        try: _premade = call("GET", "/v1/voices", auth=False)[0]["voices"]
        except RuntimeError: _premade = []
    for p in _premade:
        if p["name"].split(" - ")[0].lower() == name.lower(): return {"voice_id": p["voice_id"]}
    sys.exit(f"不认识的声音「{name}」：既不是别名、也不是 voice_id 或预置声音名。先用 voices 命令查")


def clean(text):
    """去掉中文写的语气标签（v4 只认英文标签，中文标签可能被念出来），保留英文标签"""
    return re.sub(r"\[[^\]]*\]", lambda m: "" if CJK.search(m.group()) else m.group(), text).strip()


# ── 合成 ──────────────────────────────────────────────
def tts(p, text, prev=None, nxt=None, seed=None):
    model = p.get("model", "eleven_v4")
    vs = {"stability": p.get("stability", 0.5), "similarity_boost": p.get("similarity", 0.75)}
    if not model.startswith("eleven_v4"):          # v4 没有 style / speed
        if "speed" in p: vs["speed"] = p["speed"]
        if "style" in p: vs["style"] = p["style"]
    body = {"text": text, "model_id": model, "voice_settings": vs}
    if p.get("lang", "zh") and model != "eleven_multilingual_v2": body["language_code"] = p.get("lang", "zh")
    if seed is not None: body["seed"] = seed
    if prev: body["previous_text"] = prev
    if nxt: body["next_text"] = nxt
    try:
        r, h = call("POST", f"/v1/text-to-speech/{p['voice_id']}/with-timestamps", body, {"output_format": FMT})
    except RuntimeError as e:
        s = str(e)
        if (prev or nxt) and "HTTP 4" in s:
            print("  （这个模型不接受前后文衔接，去掉后重试）"); return tts(p, text, None, None, seed)
        if "library" in s.lower() and ("free" in s.lower() or "upgrade" in s.lower()):
            raise RuntimeError("免费档不能通过 API 用声音库里的社区声音：升级套餐，或换预置声音／自己设计的声音") from None
        raise
    al = r.get("alignment") or r.get("normalized_alignment") or {}
    return base64.b64decode(r["audio_base64"]), al, h


def save(out, audio, al, h, meta, srt=False, maxc=17):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "wb").write(audio)
    meta.update(request_id=h.get("request-id"), char_cost=h.get("character-cost"), alignment=al,
                duration=round(al["character_end_times_seconds"][-1], 3) if al.get("character_end_times_seconds") else None)
    aj = re.sub(r"\.mp3$", "", out) + ".align.json"
    json.dump(meta, open(aj, "w"), ensure_ascii=False, indent=1)
    if srt and al: open(re.sub(r"\.mp3$", "", out) + ".srt", "w").write(to_srt(al, maxc))
    return meta


# ── 字幕 ──────────────────────────────────────────────
def cues(al, maxc=17):
    """按标点断句，超过 maxc 个字再按逗号/字数断；返回 [(start, end, text)]"""
    ch, t0, t1 = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    out, buf, s = [], "", None
    def flush(i):
        nonlocal buf, s
        txt = buf.strip(PUNCT + "　")
        if txt: out.append((s, t1[i], txt))
        buf, s = "", None
    for i, c in enumerate(ch):
        if c == "[":   # 跳过英文语气标签
            continue
        if s is None and c.strip() and c not in PUNCT: s = t0[i]
        buf += c
        n = len(re.sub(f"[{re.escape(PUNCT)}]", "", buf))
        if c in "。！？；!?;" or (c in "，,、：:" and n >= maxc * 0.6) or n >= maxc: flush(i)
    if buf.strip(): flush(len(ch) - 1)
    return out


def ts(x): return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x % 1 * 1000)) % 1000:03d}"


def to_srt(al, maxc=17):
    al = strip_tag_alignment(al)
    return "\n".join(f"{k + 1}\n{ts(a)} --> {ts(b)}\n{t}\n" for k, (a, b, t) in enumerate(cues(al, maxc)))


def strip_tag_alignment(al):
    """把 [warm, bright] 这类标签从逐字时间里剔掉，免得进字幕"""
    ch, a, b = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    keep, depth = [], 0
    for i, c in enumerate(ch):
        if c == "[": depth += 1; continue
        if c == "]": depth = max(0, depth - 1); continue
        if depth == 0: keep.append(i)
    return {"characters": [ch[i] for i in keep], "character_start_times_seconds": [a[i] for i in keep], "character_end_times_seconds": [b[i] for i in keep]}


# ── 台本 ──────────────────────────────────────────────
def read_script(path, default_voice=None):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        rows = json.load(open(path)); rows = rows if isinstance(rows, list) else [dict(id=k, **v) if isinstance(v, dict) else dict(id=k, text=v) for k, v in rows.items()]
    elif ext == ".csv":
        rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    else:
        rows = []
        for n, ln in enumerate(x for x in open(path, encoding="utf-8").read().splitlines() if x.strip()):
            v, t = (ln.split("|", 1) if "|" in ln else (None, ln))
            rows.append({"id": f"L{n + 1:03d}", "voice": (v or "").strip() or None, "text": t.strip()})
    for n, r in enumerate(rows):
        r.setdefault("id", f"L{n + 1:03d}"); r["voice"] = r.get("voice") or default_voice
        if not r["voice"]: sys.exit(f"第 {n + 1} 句没有声音：台本里写 voice，或加 --voice")
    return rows


# ── 命令 ──────────────────────────────────────────────
def cmd_check():
    s, _ = call("GET", "/v1/user/subscription")
    print(f"套餐 {s.get('tier')}（{s.get('status')}）  本期已用 {s.get('character_count', 0):,} / {s.get('character_limit', 0):,}")
    if s.get("next_character_count_reset_unix"): print("额度重置于", time.strftime("%Y-%m-%d %H:%M", time.localtime(s["next_character_count_reset_unix"])))
    print("声音克隆：即时", s.get("can_use_instant_voice_cloning"), "／专业", s.get("can_use_professional_voice_cloning"))
    if s.get("tier") == "free": print("⚠ 免费档：音频不能商用；声音库里的社区声音不能通过 API 调用（只能用预置声音）")
    try: ms, _ = call("GET", "/v1/models")
    except RuntimeError as e: print("读模型列表失败（密钥可能没开 models 权限）：", e); return
    print("可做配音的模型：")
    for m in ms:
        if not m.get("can_do_text_to_speech"): continue
        zh = any(str(l.get("language_id", "")).startswith(("zh", "cmn")) for l in m.get("languages", []))
        rate = (m.get("model_rates") or {}).get("character_cost_multiplier", m.get("token_cost_factor"))
        print(f"  {m['model_id']:26s} 中文 {'✓' if zh else '·'}  单次上限 {m.get('maximum_text_length_per_request', '?')}  计费系数 {rate}")


def cmd_voices(q, library, lang, gender):
    query = {"search": q or "", "page_size": 30, "include_total_count": "false"}
    if library: query["voice_type"] = "community"
    if lang: query["language"] = lang
    if gender: query["gender"] = gender
    try: vs = call("GET", "/v2/voices", query=query)[0].get("voices", [])
    except RuntimeError as e:
        if not library: raise
        print("（v2 搜声音库失败，改用 /v1/shared-voices）", str(e)[:120])
        q1 = {k: v for k, v in query.items() if k in ("search", "page_size", "language", "gender")}
        vs = call("GET", "/v1/shared-voices", query=q1)[0].get("voices", [])
    for v in vs:
        lab = v.get("labels") or {k: v.get(k) for k in ("language", "accent", "gender", "age", "use_case")}
        lab = " ".join(f"{k}={lab[k]}" for k in ("language", "accent", "gender", "age", "use_case", "descriptive") if lab.get(k))
        print(f"{v['voice_id']}  {v.get('name', '')[:42]:42s} {v.get('category', '')}  {lab}")
        if v.get("preview_url"): print(f"{'':22s}试听 {v['preview_url']}")
    if not vs: print("没有结果")


def cmd_say(a, opt):
    p = resolve(a[1], load_voices(opt("--voices")))
    for k in ("model", "stability", "similarity", "speed"):
        if opt("--" + k): p[k] = opt("--" + k) if k == "model" else float(opt("--" + k))
    text = clean((p.get("tag", "") + " " + a[2]).strip())
    audio, al, h = tts(p, text)
    out = opt("-o", "say.mp3")
    m = save(out, audio, al, h, {"text": a[2], "sent": text, "voice": a[1], "voice_id": p["voice_id"], "model": p.get("model", "eleven_v4")}, "--srt" in a, int(opt("--max", 17)))
    print(f"写入 {out}  {m['duration']}s  字符 {m['char_cost']}  request-id {m['request_id']}")


def cmd_batch(a, opt):
    voices = load_voices(opt("--voices")); rows = read_script(a[1], opt("--voice"))
    outdir = opt("-o") or sys.exit("batch 要 -o 输出目录"); suf = opt("--suffix", "")
    only = set(opt("--only").split(",")) if opt("--only") else None
    os.makedirs(outdir, exist_ok=True)
    man_path = os.path.join(outdir, "manifest.json")
    man = json.load(open(man_path)) if os.path.exists(man_path) else {}
    done = skip = cost = 0; cache = {}
    for r in rows:
        if only and r["id"] not in only: continue
        out = os.path.join(outdir, f"{r['id']}{suf}.mp3")
        if os.path.exists(out) and "--force" not in a: skip += 1; continue
        p = cache.setdefault(r["voice"], resolve(r["voice"], voices))
        if not p.get("voice_id"): print(f"{r['id']}: 声音「{r['voice']}」没有 voice_id，跳过"); continue
        text = clean((p.get("tag", "") + " " + r["text"]).strip())
        prev = nxt = None
        if "--stitch" in a:   # 同一个声音的上一句、下一句当前后文（各取 100 字以内）
            same = [x for x in rows if x["voice"] == r["voice"]]; k = same.index(r)
            prev = clean(same[k - 1]["text"])[-100:] if k > 0 else None
            nxt = clean(same[k + 1]["text"])[:100] if k + 1 < len(same) else None
        seed = int(hashlib.md5((r["id"] + r["text"]).encode()).hexdigest()[:8], 16)   # 同句同参数重跑算免费重生成（每句两次）
        audio, al, h = tts(p, text, prev, nxt, seed)
        m = save(out, audio, al, h, {"id": r["id"], "text": r["text"], "sent": text, "voice": r["voice"], "voice_id": p["voice_id"], "model": p.get("model", "eleven_v4")}, "--srt" in a, int(opt("--max", 17)))
        man[r["id"]] = {"file": os.path.basename(out), "duration": m["duration"], "voice": r["voice"], "text": r["text"]}
        cost += len(text); done += 1
        print(f"{r['id']:10s} {r['voice'][:12]:12s} {m['duration'] or 0:5.2f}s  {r['text'][:40]}")
        json.dump(man, open(man_path, "w"), ensure_ascii=False, indent=1)
    print(f"\n生成 {done} 句，已存在跳过 {skip} 句，按字数约 {cost:,} 字符（实际扣费以 check 为准）  → {outdir}")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "help"): print(__doc__); return
    opt = lambda name, d=None: a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else d
    try:
        if a[0] == "check": cmd_check()
        elif a[0] == "voices": cmd_voices(a[1] if len(a) > 1 and not a[1].startswith("--") else "", "--library" in a, opt("--lang"), opt("--gender"))
        elif a[0] == "say": cmd_say(a, opt)
        elif a[0] == "batch": cmd_batch(a, opt)
        elif a[0] == "srt":
            al = json.load(open(a[1]))["alignment"]; out = opt("-o", re.sub(r"\.align\.json$", "", a[1]) + ".srt")
            open(out, "w").write(to_srt(al, int(opt("--max", 17)))); print("写入", out)
        else: print(__doc__)
    except RuntimeError as e: sys.exit(str(e))


if __name__ == "__main__": main()
