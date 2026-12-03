# -*- coding: utf-8 -*-
"""火山引擎豆包语音合成（WebSocket 双向流式 V3）配音，和 eleven.py 二选一。
文档：https://docs.volcengine.com/docs/doubao-voice/websocket-bidirectional-streaming-v3?lang=zh

产物和 eleven.py 同名同格式：<目录>/<句号>.mp3 ＋ <句号>.align.json（逐字起止秒），voice.py 及后面的步骤不用改。

  python3 doubao.py batch ../vo/lines.json -o ../vo/raw --speaker <音色ID> [--resource seed-tts-2.0] [--rate 0] [--only L01,L02] [--force]
  python3 doubao.py say "示例财富 金融小课堂。" -o test.mp3 --speaker <音色ID>

鉴权（任选一种；脚本不打印、不写进任何文件，技能里也不放）：
  新版控制台：环境变量 DOUBAO_API_KEY，或文件 ~/.config/doubao/key 写 {"api_key": "…"}
  旧版控制台：环境变量 DOUBAO_APP_ID ＋ DOUBAO_ACCESS_KEY，或文件里写 {"app_id": "…", "access_key": "…"}
音色和资源要配对：2.0 音色用 --resource seed-tts-2.0（默认，逐字时间按原文给）；
  1.0 音色（名字常见 _mars_bigtts、_moon_bigtts）用 --resource seed-tts-1.0（时间按读法给，数字会和原文对不齐，脚本按比例补）。
  复刻音色用 seed-icl-2.0／seed-icl-1.0。音色 ID 在火山控制台的音色列表里查。
依赖：pip install websockets
"""
import argparse, gzip, json, os, struct, subprocess, sys, uuid

URL = os.environ.get("DOUBAO_TTS_URL", "wss://openspeech.bytedance.com/api/v3/tts/bidirection")
EV = dict(StartConnection=1, FinishConnection=2, ConnectionStarted=50, ConnectionFailed=51, ConnectionFinished=52,
          StartSession=100, CancelSession=101, FinishSession=102, SessionStarted=150, SessionCanceled=151,
          SessionFinished=152, SessionFailed=153, TaskRequest=200, TTSSentenceStart=350, TTSSentenceEnd=351, TTSResponse=352)
FULL_CLIENT, FULL_SERVER, AUDIO_ONLY, ERROR = 0b0001, 0b1001, 0b1011, 0b1111
SESSION_EVENTS = {100, 101, 102, 150, 151, 152, 153, 200, 350, 351, 352}
CONN_ID_EVENTS = {50, 51, 52}


# ── 鉴权：只读环境变量或本机文件
def headers(resource):
    k = {}
    p = os.path.expanduser("~/.config/doubao/key")
    if os.path.exists(p):
        try:
            k = json.load(open(p, encoding="utf-8"))
        except ValueError:
            k = {"api_key": open(p, encoding="utf-8").read().strip()}
    api = os.environ.get("DOUBAO_API_KEY") or k.get("api_key")
    app = os.environ.get("DOUBAO_APP_ID") or k.get("app_id")
    acc = os.environ.get("DOUBAO_ACCESS_KEY") or k.get("access_key")
    h = {"X-Api-Resource-Id": resource, "X-Api-Connect-Id": str(uuid.uuid4())}
    if api:
        h["X-Api-Key"] = api
    elif app and acc:
        h["X-Api-App-Id"], h["X-Api-Access-Key"] = str(app), acc
    else:
        sys.exit("没有豆包语音的鉴权：设环境变量 DOUBAO_API_KEY（或 DOUBAO_APP_ID＋DOUBAO_ACCESS_KEY），或写进 ~/.config/doubao/key")
    return h


# ── 二进制帧：4 字节头（版本 1、头长 4）＋事件号＋会话号＋负载，全部大端
def frame(event, payload=b"{}", session=None, mtype=FULL_CLIENT, ser=1):
    if isinstance(payload, (dict, list)):
        payload = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    b = bytes([0x11, (mtype << 4) | 0b0100, (ser << 4) | 0, 0]) + struct.pack(">i", event)
    if session is not None:
        sid = session.encode("utf-8")
        b += struct.pack(">I", len(sid)) + sid
    return b + struct.pack(">I", len(payload)) + payload


def _lp(data, i):
    """读一段「uint32 长度＋内容」，越界返回 None。"""
    if i + 4 > len(data):
        return None, i
    n = struct.unpack(">I", data[i:i + 4])[0]
    if i + 4 + n > len(data):
        return None, i
    return data[i + 4:i + 4 + n], i + 4 + n


def parse(data):
    """返回 dict(type, event, session, code, payload)。payload：JSON 已解析，音频是 bytes。"""
    if isinstance(data, str):
        return {"type": "text", "event": None, "payload": data}
    hs = (data[0] & 0x0F) * 4
    mtype, flags = data[1] >> 4, data[1] & 0x0F
    ser, comp = data[2] >> 4, data[2] & 0x0F
    i, out = hs, {"type": mtype, "event": None, "session": None, "code": None}
    if mtype == ERROR:
        out["code"] = struct.unpack(">I", data[i:i + 4])[0]
        i += 4
        body, j = _lp(data, i)
        raw = body if body is not None and j == len(data) else data[i:]
    else:
        if flags & 0b0100:
            out["event"] = struct.unpack(">i", data[i:i + 4])[0]
            i += 4
        raw = None
        if True:  # 先按「会话号／连接号＋负载」读，长度对不上再按「只有负载」读（字幕等事件的编号文档没写，不靠事件号判断）
            sid, j = _lp(data, i)
            if sid is not None:
                body, k = _lp(data, j)
                if body is not None and k == len(data):
                    out["session"], raw = sid.decode("utf-8", "replace"), body
        if raw is None:
            body, k = _lp(data, i)
            raw = body if body is not None else data[i:]
    if comp == 1:
        raw = gzip.decompress(raw)
    if ser == 1 or mtype == ERROR:
        try:
            raw = json.loads(raw.decode("utf-8")) if raw else {}
        except ValueError:
            raw = raw.decode("utf-8", "replace")
    out["payload"] = raw
    return out


def _words(obj, acc):
    """在任意 JSON 里找 words 列表（字幕事件和句末事件的位置文档没写死，统一递归找）。"""
    if isinstance(obj, dict):
        if isinstance(obj.get("words"), list) and obj["words"] and isinstance(obj["words"][0], dict) and "startTime" in obj["words"][0]:
            acc.append(obj["words"])
            return
        for v in obj.values():
            _words(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            _words(v, acc)
    elif isinstance(obj, str) and obj[:1] in "{[":
        try:
            _words(json.loads(obj), acc)
        except ValueError:
            pass


def align(text, words, dur):
    """把服务端的词时间对到原文每个字上，输出 ElevenLabs 同格式。对不上的字（标点、数字读法）按前后插值。"""
    ws = []
    for w in words:
        s, e = float(w.get("startTime", 0)), float(w.get("endTime", 0))
        ws.append((str(w.get("word", "")), s, e))
    if ws and dur and max(e for _, _, e in ws) > dur * 5:  # 单位是毫秒时换成秒
        ws = [(t, s / 1000, e / 1000) for t, s, e in ws]
    n = len(text)
    S, E = [None] * n, [None] * n
    pos = 0
    for t, s, e in ws:
        t = t.strip()
        if not t:
            continue
        k = text.find(t, pos)
        if k < 0 or k - pos > 6:
            continue
        step = (e - s) / max(1, len(t))
        for q in range(len(t)):
            S[k + q], E[k + q] = s + q * step, s + (q + 1) * step
        pos = k + len(t)
    known = [q for q in range(n) if S[q] is not None]
    if not known:  # 一个都对不上：整句按字数均分
        step = (dur or n * 0.2) / max(1, n)
        S = [q * step for q in range(n)]
        E = [(q + 1) * step for q in range(n)]
    else:
        for q in range(n):
            if S[q] is None:
                prev = max((x for x in known if x < q), default=None)
                nxt = min((x for x in known if x > q), default=None)
                a = E[prev] if prev is not None else 0.0
                b = S[nxt] if nxt is not None else (dur or a)
                gap = [x for x in range(q, nxt if nxt is not None else n) if S[x] is None]
                step = max(0.0, b - a) / max(1, len(gap))
                for m, x in enumerate(gap):
                    S[x], E[x] = a + m * step, a + (m + 1) * step
    return {"characters": list(text), "character_start_times_seconds": [round(x, 3) for x in S],
            "character_end_times_seconds": [round(x, 3) for x in E]}


def duration(path):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                    capture_output=True, text=True).stdout.strip())
    except Exception:
        return 0.0


def connect(resource):
    try:
        from websockets.sync.client import connect as ws_connect
    except ImportError:
        sys.exit("缺 websockets：pip install websockets")
    h = headers(resource)
    try:
        ws = ws_connect(URL, additional_headers=h, max_size=None, open_timeout=20)
    except TypeError:
        ws = ws_connect(URL, extra_headers=h, max_size=None, open_timeout=20)
    except Exception as e:  # 握手失败：多半是鉴权或资源 ID 不对；不回显请求头
        sys.exit(f"连接豆包语音失败：{type(e).__name__} {str(e)[:200]}")
    ws.send(frame(EV["StartConnection"], b"{}"))
    r = parse(ws.recv(timeout=20))
    if r["event"] != EV["ConnectionStarted"]:
        sys.exit(f"建连失败：{r.get('code') or ''} {r['payload']}")
    return ws


def synth(ws, text, a):
    """一句一个会话：StartSession → TaskRequest → FinishSession，收到 SessionFinished 为止。返回 (音频 bytes, 词时间列表)。"""
    sid = uuid.uuid4().hex
    ap = {"format": "mp3", "sample_rate": 44100, "speech_rate": a.rate, "loudness_rate": a.loud}
    if a.resource.endswith("2.0"):
        ap["enable_subtitle"] = True
    else:
        ap["enable_timestamp"] = True
    req = {"speaker": a.speaker, "audio_params": ap}
    if a.emotion:
        ap["emotion"] = a.emotion
    base = {"user": {"uid": "ifa-kepu"}, "namespace": "BidirectionalTTS"}
    ws.send(frame(EV["StartSession"], dict(base, event=EV["StartSession"], req_params=req), session=sid))
    r = parse(ws.recv(timeout=20))
    if r["event"] != EV["SessionStarted"]:
        raise RuntimeError(f"开会话失败：{r.get('code') or ''} {r['payload']}")
    ws.send(frame(EV["TaskRequest"], dict(base, event=EV["TaskRequest"], req_params=dict(req, text=text)), session=sid))
    ws.send(frame(EV["FinishSession"], b"{}", session=sid))
    audio, words = bytearray(), []
    while True:
        r = parse(ws.recv(timeout=60))
        if r["type"] == ERROR or r["event"] == EV["SessionFailed"]:
            raise RuntimeError(f"合成失败：{r.get('code') or ''} {r['payload']}")
        if r["event"] == EV["TTSResponse"] and isinstance(r["payload"], (bytes, bytearray)):
            audio += r["payload"]
        elif isinstance(r["payload"], (dict, list, str)):
            acc = []
            _words(r["payload"], acc)
            for w in acc:
                words += w
        if r["event"] == EV["SessionFinished"]:
            p = r["payload"] if isinstance(r["payload"], dict) else {}
            if p.get("status_code") not in (None, 20000000):
                raise RuntimeError(f"会话结束异常：{p.get('status_code')} {p.get('message')}")
            return bytes(audio), words


def write_line(ws, lid, text, a):
    mp3 = os.path.join(a.out, lid + ".mp3")
    audio, words = synth(ws, text, a)
    if not audio:
        raise RuntimeError(f"{lid} 没有收到音频")
    open(mp3, "wb").write(audio)
    d = duration(mp3)
    json.dump({"alignment": align(text, words, d), "provider": "doubao", "speaker": a.speaker, "resource": a.resource,
               "words": len(words)}, open(os.path.join(a.out, lid + ".align.json"), "w", encoding="utf-8"), ensure_ascii=False)
    note = "" if words else "（没收到逐字时间，按字数均分；画面卡点会不准）"
    print(f"{lid}  {d:5.2f}s  {text[:24]}{note}")
    return d


def bye(ws):
    """FinishConnection，等 ConnectionFinished 再断开。"""
    try:
        ws.send(frame(EV["FinishConnection"], b"{}"))
        for _ in range(5):
            if parse(ws.recv(timeout=5))["event"] == EV["ConnectionFinished"]:
                break
    except Exception:
        pass
    try:
        ws.close()
    except Exception:
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("batch", "say"):
        p = sub.add_parser(name)
        p.add_argument("src", help="batch：lines.json；say：一段文字")
        p.add_argument("-o", "--out", required=True, help="batch：输出目录；say：输出 mp3")
        p.add_argument("--speaker", required=True, help="音色 ID（火山控制台音色列表里查）")
        p.add_argument("--resource", default="seed-tts-2.0", help="seed-tts-2.0（默认）｜seed-tts-1.0｜seed-icl-2.0｜seed-icl-1.0")
        p.add_argument("--rate", type=int, default=0, help="语速 -50～100，0 为正常，科普片建议 0～10")
        p.add_argument("--loud", type=int, default=0, help="音量 -50～100")
        p.add_argument("--emotion", default="", help="情感（看音色是否支持）")
        p.add_argument("--only", default="", help="只重出这些句，逗号分隔")
        p.add_argument("--force", action="store_true", help="已有的也重出")
    a = ap.parse_args()
    if a.cmd == "say":
        out = os.path.abspath(a.out)
        a.out = os.path.dirname(out) or "."
        ws = connect(a.resource)
        try:
            write_line(ws, os.path.splitext(os.path.basename(out))[0], a.src, a)
        finally:
            bye(ws)
        return
    lines = json.load(open(a.src, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    only = {x.strip() for x in a.only.split(",") if x.strip()}
    todo = [l for l in lines if (not only or l["id"] in only) and (a.force or only or not os.path.exists(os.path.join(a.out, l["id"] + ".mp3")))]
    if not todo:
        print("都已生成；要重出加 --force 或 --only")
        return
    ws = connect(a.resource)
    total = 0.0
    try:
        for l in todo:
            total += write_line(ws, l["id"], l["text"], a)
    finally:
        bye(ws)
    print(f"完成 {len(todo)} 句，共 {total:.1f} 秒 → {a.out}")


if __name__ == "__main__":
    main()
