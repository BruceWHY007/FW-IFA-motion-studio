# FW-IFA 科普动效 · motion-studio

把一份**金融科普文档**（债券、结构化产品、保险、基金、汇率、税务……）做成 2–3 分钟的**竖版动效科普片**：没有实拍、没有真人出镜。Agent（Claude Code、Codex 等）按技能一次做完口播稿、配音、配乐、素材、画面代码、检查和导出，交付的是 [OpenMotion](https://github.com/nexu-io/openmotion) 里**可以直接编辑的工程**和 MP4。

> 当前版本 **v2.0.0**（2026-12-03）。各版本改动见文末「版本记录」。

![七套模板预览（离线自检画面）](docs/styles-preview.jpg)

*上图是离线自检的画面：同一段示例内容，七套模板各一行，从左到右依次是片头 logo、栏目名、本课题目、定义段（实拍窗口按模板调色）、落版。中间的主物件是占位图，实际每支片按内容画。*

> **版权与许可**：版权归作者 BruceWHY007 所有。只限非商业用途免费使用（个人学习、研究、自用等），许可证是 PolyForm Noncommercial 1.0.0，全文见 [LICENSE](LICENSE)。商业用途（包括为公司或客户制作视频）请先通过 GitHub Issues 联系作者取得授权。

## 它做什么

- **七套模板，一行切换**：在片子代码开头写 `use_style("F")`，背景怎么动、细节件、字幕和章节条配色、实拍怎么调色，一起换掉。

  | 模板 | 适合讲 | 外壳 |
  |-|-|-|
  | A 证券 | 一样东西是什么：凭证、合同、工具 | 墨蓝底、慢转花饰纹、雕刻纹凭证 |
  | A2 证券·数字 | 同 A，想更简约、更有科技感 | 深蓝细网格、十字标、刻度表盘 |
  | B 蓝图 | 拆机制：由哪几部分组成、钱怎么流 | 蓝晒图纸、双线图框、标题栏、等轴测分解图 |
  | C 刊物 | 观念、道理、历史 | 暖白杂志纸、刊头、窗光影子、半调照片 |
  | D 雾金 | 身份、家庭、传承，要高级感 | 暖雾＋祖母绿雾、光束、尘埃、香槟金拱窗 |
  | E 终端 | 数字、价格、区间、走势 | 压暗的实拍底、网格、取景框、走动的时间码 |
  | F 栅格 | 规则、条款、阈值（结构化产品、期权） | 暖纸 12 栏网格、色光漂移、套准线、风险章整屏翻深 |

- **标准片头和落版**：「机构名 栏目名 · 第 NN 课 · 题目」，接一句话直接定义；落版带投教声明。时间挂在口播第一句的逐字时间上，片头的字就是字幕。
- **画面跟着说话走**：每个元素在说到那个词时出现（`at("L05", "票息")`），不按段落整块出。一支片一个主物件，它的状态变化就是知识点本身，不做成一页一页的 PPT。
- **两家配音，二选一**：ElevenLabs，或火山引擎豆包语音（双向流式 V3）。两家都输出同一种逐字时间格式，后面的流程不用改。
- **配乐、音效、素材**：按章节分段作曲并给人声让位；音效由程序合成、没有音调；Pexels 搜实拍素材出预览拼图，挑好后按模板统一调色。
- **检查和导出**：版面检查、抽帧审片、存版本，导出 MP4 和可编辑工程。

## 安装

**基础是 OpenMotion**（开源本地动效视频工作台）：https://github.com/nexu-io/openmotion 。本技能在 `@openmotion/app` 0.2.1 上测试通过，安装脚本会帮你装好。

1. 装技能：

   ```bash
   npx skills add BruceWHY007/FW-IFA-motion-studio -g --agent claude-code
   ```

   技能会装到 `~/.agents/skills/fw-ifa-motion-studio`。用其他 Agent 时，把 `claude-code` 换成 `codex` 等。

2. 装依赖（Windows 把 `python3` 换成 `py -3.11`）：

   ```bash
   cd ~/.agents/skills/fw-ifa-motion-studio
   python3 scripts/setup.py --check     # 只检查，看缺什么
   python3 scripts/setup.py             # 装 OpenMotion 0.2.1、pillow、numpy、websockets，查字体和 key
   ```

3. 离线自检（不联网、不用配音，七套模板各合成一遍，最后出一张拼图，就是上面那张图）：

   ```bash
   python3 scripts/selftest.py
   ```

需要提前装好：Node 22.18+、ffmpeg、Python 3.9+、Chrome。标题和字幕用阿里巴巴普惠体 Bold／Medium／Heavy，免费商用但不能随仓库分发，请到 https://www.alibabafonts.com/ 下载安装。

## 换成你们自己的品牌

仓库里带的是占位品牌「示例财富 · DEMO WEALTH」和占位 logo。打开 `assets/brand/brand.json`，改成你们的机构名和栏目名：

```json
{ "org": "示例财富", "org_en": "DEMO WEALTH", "mark": "", "series": "金融小课堂", "series_en": "FINANCE CLASS",
  "logo": "logo-white.png", "logo_ink": "logo-ink.png" }
```

- `mark` 是栏目名前面的拉丁字标，片头会放大显示，比如 `"IFA"` 会显示成「**IFA** 金融小课堂」；不需要就留空。
- logo 放在同一个文件夹：反白版用于深色底，墨稿用于浅色底，透明 PNG，宽约 1200px。
- 新建工程时会把这份配置复制进工程，单支片要换的话，改工程里那份就行。
- 口播第一句跟着变成「机构名 栏目名。今天讲：题目。」。

## key 自己申请，只放在自己电脑上

技能里没有任何 key，脚本只从环境变量或本机文件读，也不会打印出来。不要把 key 写进技能、工程或口播稿。

| 用途 | 去哪申请 | 放在哪 |
|-|-|-|
| 配音（选 A），配乐也用它 | ElevenLabs（付费档才能商用） | `ELEVENLABS_API_KEY`，或 `~/.config/elevenlabs/key` |
| 配音（选 B） | 火山引擎控制台 → 豆包语音 → API Key | `DOUBAO_API_KEY`（或 `DOUBAO_APP_ID`＋`DOUBAO_ACCESS_KEY`），或 `~/.config/doubao/key` |
| 实拍素材 | https://www.pexels.com/api/ （免费） | `PEXELS_API_KEY`，或 `~/.config/pexels/key` |

## 最短用法

把文档交给 Agent，说：

> 用 FW-IFA-motion-studio 把这份文档做成科普片，模板用 F 栅格，第 03 课。配音用豆包，音色 zh_female_xxx。

没想好用哪套模板，就让 Agent 按 `references/07-七套模板.md` 推荐。完整流程见 [`skills/FW-IFA-motion-studio/SKILL.md`](skills/FW-IFA-motion-studio/SKILL.md)，同事上手说明见同目录的 `README.md`。

## 状态

- macOS：整条流程实测通过，用 ElevenLabs 配音做完两支成片；七套模板离线自检通过。
- 豆包语音：按官方协议文档实现，在本地模拟服务器上跑通了音频、逐字时间和时间轴；还没有用真实账号测过。第一次用请先 `python3 scripts/doubao.py say "一句话" -o test.mp3 --speaker <音色ID>` 试一句。
- Pexels 检索：按官方 API 写成，还没有用真实 key 跑过。
- Windows：脚本按跨平台写法写成，自检的 ffmpeg 拼图不依赖 glob；还没在 Windows 真机上跑过。

## 版本记录

**v2.0.0 · 2026-12-03 · 七套模板一行切换，首个公开版**
- 七套模板（A 证券、A2 证券·数字、B 蓝图、C 刊物、D 雾金、E 终端、F 栅格）用 `use_style` 一行切换，标准片头和落版做成组件。
- 新增火山引擎豆包语音配音和 Pexels 检索；机构名、栏目名、logo 改成配置文件。
- 一键安装脚本和离线自检，macOS／Windows 通用。

## 第三方资源与许可

- 代码：版权归作者 BruceWHY007 所有，自 2026-12-18 起采用 PolyForm Noncommercial 1.0.0（见 LICENSE），只限非商业用途；商业用途请先联系作者取得授权。
- 字体（随技能附带，许可证文件在字体旁边）：Noto Serif SC、Cormorant Garamond、Inter、IBM Plex Mono，均为 SIL Open Font License 1.1。
- 阿里巴巴普惠体不随仓库分发，请到官网下载安装。
- 纸纹、颗粒、音效：程序生成（`scripts/new_film.py`、`scripts/gen_sfx.py`），没有版权问题。
- OpenMotion（Apache-2.0）不随本仓库分发，由安装脚本从官方 npm 包安装。
- 实拍素材来自 Pexels（Pexels License），每支片的来源和授权由 `pexels.py` 记在工程里；示例里的素材清单见 `examples/债券投资入门/broll.json`。
- 配音和配乐由你自己的 ElevenLabs 或火山引擎账号生成，商用前请确认所用套餐的授权。
