# -*- coding: utf-8 -*-
"""FW-IFA-motion-studio 一键安装（macOS／Windows／Linux）。先装基础 OpenMotion，再装本技能的依赖，查字体和 key，最后自检。

基础：OpenMotion（开源本地动效视频工作台，本技能的工程、预览、编辑器、导出都靠它）
  GitHub   https://github.com/nexu-io/openmotion
  安装说明 https://github.com/nexu-io/openmotion/blob/main/docs/install.md（npm 发布版，本技能用这个）
  版本与校验 https://releases.open-design.ai/motion
  本技能在 @openmotion/app 0.2.1 上测试通过。源码安装需要 Node 26，不推荐。

用法：
  python setup.py --check                      只检查，不安装
  python setup.py                              装到 Claude Code（默认）
  python setup.py --host claude --host deepseek --profile desktop
  python setup.py --host codex                 Codex：如果已经用 claude 装过，只登记 MCP，不再复制一份技能
Windows 用 py 代替 python。
"""
import argparse, json, os, platform, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OM_VERSION = "0.2.1"
GITHUB = "https://github.com/nexu-io/openmotion"
SYS = platform.system()
IS_WIN = SYS == "Windows"


def say(ok, name, msg=""):
    print(f"{'✓' if ok else '✗'} {name:14s}{msg}")
    return ok


def run(cmd, **kw):
    print("  $ " + " ".join(cmd))
    return subprocess.run(cmd, **kw)


def om_home():
    if os.environ.get("OPENMOTION_HOME"):
        return os.environ["OPENMOTION_HOME"]
    if IS_WIN:
        return os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "openmotion")
    return os.path.join(os.path.expanduser("~"), ".local", "share", "openmotion")


def node_version():
    n = shutil.which("node")
    if not n:
        return None
    v = subprocess.check_output([n, "--version"], text=True).strip().lstrip("v")
    return tuple(int(x) for x in v.split(".")[:3])


def install_hint(what):
    return {
        "node": {"Darwin": "brew install node@22（或 Volta：volta install node@22）", "Windows": "winget install OpenJS.NodeJS.LTS"}.get(SYS, "用发行版包管理器装 Node 22.18+"),
        "ffmpeg": {"Darwin": "brew install ffmpeg", "Windows": "winget install Gyan.FFmpeg（装完重开终端）"}.get(SYS, "apt install ffmpeg"),
        "chrome": {"Windows": "winget install Google.Chrome"}.get(SYS, "安装 Google Chrome"),
    }[what]


def main():
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="只检查，不安装")
    ap.add_argument("--host", action="append", choices=["claude", "codex", "deepseek"], help="把 OpenMotion 接到哪个 Agent，可以写多次；默认 claude")
    ap.add_argument("--profile", default=None, help="DeepSeek Harness 的配置档名（--host deepseek 时用）")
    ap.add_argument("--version", default=OM_VERSION, help=f"OpenMotion 版本，默认 {OM_VERSION}（本技能测过的版本）")
    ap.add_argument("--upgrade", action="store_true", help="已装也按 --version 重装")
    a = ap.parse_args()
    hosts = a.host or ["claude"]
    print(f"基础：OpenMotion  {GITHUB}\n系统：{platform.platform()}\n")
    blockers = []

    # 1 Node
    nv = node_version()
    if not say(bool(nv and nv >= (22, 18)), "Node 22.18+", f"{'.'.join(map(str, nv)) if nv else '没有'}" + ("" if nv and nv >= (22, 18) else f" → {install_hint('node')}")):
        blockers.append("node")
    # 2 ffmpeg
    for exe in ("ffmpeg", "ffprobe"):
        if not say(bool(shutil.which(exe)), exe, shutil.which(exe) or f"没有 → {install_hint('ffmpeg')}"):
            blockers.append(exe)
    # 3 Python
    pv = sys.version_info[:2]
    if not say(pv >= (3, 9), "Python", f"{pv[0]}.{pv[1]}" + ("" if pv >= (3, 9) else " → 需要 3.9 以上（Windows 用 py -3.11 运行本脚本）")):
        blockers.append("python")
    for mod, pkg in (("PIL", "pillow"), ("numpy", "numpy"), ("websockets", "websockets")):
        try:
            __import__(mod)
            say(True, pkg)
        except Exception:
            if a.check:
                say(False, pkg, f"没有 → {sys.executable} -m pip install {pkg}")
            else:
                run([sys.executable, "-m", "pip", "install", pkg])
    # 4 字体：阿里巴巴普惠体装在系统里（免费商用）；宋体、Garamond、Inter、等宽字已随技能附带
    sys.path.insert(0, HERE)
    from new_film import find_puhuiti  # noqa: E402
    lack = [w for w in ("Bold", "Medium", "Heavy") if not find_puhuiti(w)]
    if not say(not lack, "阿里巴巴普惠体", "Bold／Medium／Heavy 都在" if not lack else f"缺 {'、'.join(lack)} → https://www.alibabafonts.com/ 下载 Alibaba-PuHuiTi-{lack[0]}.otf 等，装进系统字体"):
        blockers.append("puhuiti")
    # 5 key：只看有没有，不打印内容
    home = os.path.expanduser("~")
    el = bool(os.environ.get("ELEVENLABS_API_KEY")) or os.path.exists(os.path.join(home, ".config", "elevenlabs", "key"))
    db = bool(os.environ.get("DOUBAO_API_KEY") or (os.environ.get("DOUBAO_APP_ID") and os.environ.get("DOUBAO_ACCESS_KEY"))) \
        or os.path.exists(os.path.join(home, ".config", "doubao", "key"))
    say(el, "ElevenLabs", "已配置" if el else "没有 → 配音（eleven.py）和配乐（music.py）用：写进 ~/.config/elevenlabs/key，或设环境变量 ELEVENLABS_API_KEY")
    say(db, "豆包语音", "已配置" if db else "没有 → 配音（doubao.py）用：写进 ~/.config/doubao/key，或设环境变量 DOUBAO_API_KEY")
    if not (el or db):
        blockers.append("配音 key（ElevenLabs 或豆包，至少一个）")
    px = bool(os.environ.get("PEXELS_API_KEY")) or os.path.exists(os.path.join(home, ".config", "pexels", "key"))
    say(px, "Pexels key", "已配置" if px else "没有（可选）→ 搜实拍素材用，https://www.pexels.com/api/ 免费申请，写进 ~/.config/pexels/key")
    # 5 Chrome（没有也能用，OpenMotion 会自己下载，但走代理可能失败）
    from om import chrome  # noqa: E402
    say(bool(chrome()), "Chrome", chrome() or f"没有（OpenMotion 会自己下载；网络受限时先 {install_hint('chrome')}）")

    # 6 OpenMotion
    ins_p = os.path.join(om_home(), "install.json")
    cur = json.load(open(ins_p, encoding="utf-8")).get("version") if os.path.exists(ins_p) else None
    need = a.upgrade or cur is None
    say(bool(cur), "OpenMotion", f"{cur} @ {om_home()}" if cur else f"没装（{GITHUB}）")
    if cur and cur != a.version:
        print(f"  ⚠️ 已装 {cur}，本技能测的是 {OM_VERSION}；要换版本加 --upgrade --version X.Y.Z")
    if need and not a.check:
        if "node" in blockers:
            sys.exit("先装好 Node 22.18+ 再运行本脚本")
        npx = shutil.which("npx") or "npx"
        pkg = ["--yes", "--package", f"@openmotion/app@{a.version}", "openmotion", "setup"]
        skills_dir = os.path.join(os.path.expanduser("~"), ".agents", "skills")
        for h in hosts:
            if h == "claude":
                run([npx, *pkg, "--host", "claude", "--skills-dir", skills_dir], check=True, shell=IS_WIN)
            elif h == "deepseek":
                run([npx, *pkg, "--host", "deepseek", *(["--profile", a.profile] if a.profile else [])], check=True, shell=IS_WIN)
            elif h == "codex":
                if "claude" in hosts or os.path.exists(os.path.join(skills_dir, "openmotion-director")):
                    # 技能已在 ~/.agents/skills，Codex 会直接读到；再跑 setup --host codex 会多复制一份，只登记 MCP
                    ins = json.load(open(ins_p, encoding="utf-8")) if os.path.exists(ins_p) else None
                    if ins and shutil.which("codex"):
                        run(["codex", "mcp", "add", "openmotion", "--", shutil.which("node"), ins["launcher"]], shell=IS_WIN)
                    else:
                        print("  ⚠️ 先装 claude 宿主，再重跑 --host codex；或者没有 codex 命令行，手动登记 MCP")
                else:
                    run([npx, *pkg, "--host", "codex"], check=True, shell=IS_WIN)
        local_fix = os.path.join(os.path.expanduser("~"), ".local", "share", "openmotion-local", "use-local-tools.sh")
        if os.path.exists(local_fix):  # 本机若有本地化补丁（把 OpenMotion 指到本机 Chrome 和 ffmpeg），装完重新打上
            run(["bash", local_fix])
    elif need:
        print(f"  → 安装：python setup.py（会执行 npx --yes --package @openmotion/app@{a.version} openmotion setup --host claude --skills-dir ~/.agents/skills）")

    # 7 自检
    print("\n自检：")
    subprocess.run([sys.executable, os.path.join(HERE, "om.py"), "doctor"])
    if blockers:
        print(f"\n还缺：{', '.join(blockers)}。装好后重跑 python setup.py --check")
    else:
        print("\n基础环境就绪。下一步跑 python3 scripts/selftest.py 离线自检（七套模板各合成一遍、出一张拼图）；"
              "通过后把一份科普文档发给 Agent，说「用 FW-IFA-motion-studio 做成科普片，模板用 F」。")


if __name__ == "__main__":
    main()
