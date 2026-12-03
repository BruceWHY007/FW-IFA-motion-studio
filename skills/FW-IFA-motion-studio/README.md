# FW-IFA-motion-studio · 同事上手说明

把一份金融科普文档，做成 2–3 分钟的竖版「金融小课堂」动效片。没有实拍、没有真人出镜，由 Agent（Claude Code 或 Codex）按本技能一次做完：口播稿、配音、配乐、素材、画面代码、检查、导出。

## 一、安装（第一次，约 15 分钟）

1. 把整个 `FW-IFA-motion-studio` 文件夹放进 `~/.agents/skills/`。Windows 放在 `C:\Users\你的用户名\.agents\skills\`。
2. 先装好这几样：
   - Node 22.18 以上。Mac：`brew install node@22`；Windows：`winget install OpenJS.NodeJS.LTS`。
   - ffmpeg。Mac：`brew install ffmpeg`；Windows：`winget install Gyan.FFmpeg`。
   - Python 3.9 以上。
   - Google Chrome。
3. 安装阿里巴巴普惠体的 Bold、Medium、Heavy 三个字重（免费商用，https://www.alibabafonts.com/）。其他字体技能里已经带了。
4. 运行安装脚本。Windows 把 `python3` 换成 `py -3.11`：
   ```
   cd ~/.agents/skills/FW-IFA-motion-studio
   python3 scripts/setup.py
   ```
   脚本做这几件事：
   - 装 OpenMotion 0.2.1，并接到 Claude Code；
   - 装 pillow、numpy、websockets 三个 Python 库；
   - 检查字体和 key 齐不齐。
5. 运行离线自检：
   ```
   python3 scripts/selftest.py
   ```
   七套模板会各合成一遍，最后输出一张拼图。七行都出图，就说明装好了。

## 二、key 自己申请，只放在自己电脑上

技能里没有任何 key。每个人用自己的账号申请，存在本机的环境变量或下面这几个文件里。不要写进技能文件夹、工程文件夹、口播稿，也不要发到群里。

| 用途 | 去哪申请 | 放在哪 |
|---|---|---|
| 配音（选 A） | ElevenLabs（付费档才能商用；配乐也用它） | `~/.config/elevenlabs/key`，或环境变量 `ELEVENLABS_API_KEY` |
| 配音（选 B） | 火山引擎控制台 → 豆包语音 → API Key | `~/.config/doubao/key`，内容写 `{"api_key": "…"}`；或环境变量 `DOUBAO_API_KEY` |
| 实拍素材 | https://www.pexels.com/api/ （免费） | `~/.config/pexels/key`，或环境变量 `PEXELS_API_KEY` |

- 配音两个渠道选一个就行。不用 ElevenLabs 的话，配乐要从别处拿，比如团队音乐库或自己上传的曲子。
- Mac 上存好 key 后执行一次 `chmod 600 ~/.config/*/key`，只让自己能读。
- 豆包的音色 ID 在火山控制台的音色列表里查。2.0 音色用默认设置；1.0 音色要加 `--resource seed-tts-1.0`。

## 三、怎么用

在 Claude Code 里把文档发给 Agent，说清楚题目、模板和第几课。例如：

> 用 FW-IFA-motion-studio 把这份文档做成科普片，模板用 F 栅格，第 03 课。配音用豆包，音色 zh_female_xxx。

没想好用哪套模板，就让 Agent 按 `references/07-七套模板.md` 推荐。

Agent 会按下面的顺序做完：
1. 建工程目录；
2. 写口播稿，第一句固定是「示例财富 金融小课堂。今天讲：……」；
3. 配音，得到逐字时间；
4. 配乐，并让配乐给人声让位；
5. 搜实拍素材；
6. 写画面代码；
7. 抽帧检查；
8. 导出 MP4 和可编辑工程。

成片放在 `项目目录/成片/`。在 OpenMotion Studio 里可以逐个元素修改。

## 四、七套模板

| 模板 | 适合讲 |
|---|---|
| A 证券 | 一样东西是什么：凭证、合同、工具 |
| A2 证券·数字 | 和 A 同类，想更简约、更有科技感时用 |
| B 蓝图 | 拆机制：由哪几部分组成、钱怎么流 |
| C 刊物 | 讲观念、讲道理、讲历史 |
| D 雾金 | 讲身份、家庭、传承，要高级感 |
| E 终端 | 讲数字、价格、区间、走势 |
| F 栅格 | 讲规则、条款、阈值，比如结构化产品、期权 |

模板只负责外壳：背景、细节件、字幕配色和实拍处理。每支片的主物件按内容重新设计。七套的样子见仓库首页的预览图。

## 五、规矩（Agent 会照着做，审片时也按这几条看）

- 开头用标准片头：示例财富 金融小课堂 · 第 NN 课 · 题目，接一句话直接定义，不讲故事。
- 除了品牌橙，至少还有一种辅色。图形要做成物件，带投影或明暗。不用扫光。
- 没有真实数据的图都标「示意」。落版带投教声明。
- 实拍素材不能出现可辨认的人脸和品牌。
- 涉及具体产品、内部资料的片子，发布前先过合规。

## 六、常见问题

- **`selftest.py` 有几行没出图**：先运行 `python3 scripts/setup.py --check`，看还缺什么。
- **字幕或标题字体不对**：普惠体没装全。三个字重都装上，再重新运行。
- **豆包配音提示「没收到逐字时间」**：音色和资源 ID 没配对。2.0 音色用 `seed-tts-2.0`，1.0 音色用 `seed-tts-1.0`。
- **Windows 上命令报错**：把 `python3` 换成 `py -3.11`。路径里有空格时，整段路径加引号。
