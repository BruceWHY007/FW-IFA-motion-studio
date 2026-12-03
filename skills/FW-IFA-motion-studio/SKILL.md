---
name: FW-IFA-motion-studio
description: 金融知识科普短视频工作流：没有实拍、没有真人出镜，把一份科普文档（债券、结构化产品、保险、基金、汇率、税务这类金融知识）做成 2–3 分钟的竖版动效科普片，基于 OpenMotion（HyperFrames）出可编辑工程和 MP4。文档 → 口播稿（直接、专业、通俗，合规改写）→ 配音带逐字时间（ElevenLabs 或火山引擎豆包语音，二选一，key 各自放本机）→ 按章节分段作曲并避让人声 → Pexels 搜 B-roll → 七套模板一行切换（A 证券、A2 证券·数字、B 蓝图、C 刊物、D 雾金、E 终端、F 栅格）→ 标准片头＋一句话定义 → 一个贯穿全片的主物件，画面跟着逐字时间走 → 版面检查、抽帧审片 → 导出。机构名、栏目名、logo 在 assets/brand/ 里换。macOS／Windows 通用，scripts/setup.py 一键装，selftest.py 离线自检。用户说「做科普视频」「金融小课堂」「理财科普」「把这份文档做成动效视频」「投教视频」「没有实拍、纯动效」时使用。有真人口播原片的，不归这里。
---

# FW-IFA 科普动效 · motion-studio

一份科普文档 → OpenMotion 可编辑工程 → 竖版成片（1080×1920、30fps、约 −15 LUFS）。完整示例：《债券投资入门》（A 证券，167 秒），代码在 `examples/`。

命令都在**工程的 `work/scripts/` 里**运行（新建工程时脚本会复制进去）。Windows 把 `python3` 换成 `py -3.11`。

## 零、第一次用：安装和自检

```
python3 scripts/setup.py --check     # 只检查，看缺什么
python3 scripts/setup.py             # 装 OpenMotion 0.2.1（接到 Claude Code）＋ pillow numpy websockets，查字体和 key
python3 scripts/selftest.py          # 离线自检：七套模板各合成一遍，出一张拼图
```

- 基础：OpenMotion 0.2.1（https://github.com/nexu-io/openmotion）、Node 22.18+、ffmpeg、Python 3.9+、Chrome。
- 字体：宋体 Noto Serif SC、Cormorant Garamond、Inter、IBM Plex Mono 随技能附带（OFL）；阿里巴巴普惠体 Bold／Medium／Heavy 装在系统里（免费商用，https://www.alibabafonts.com/）。
- key 各人自己申请，只放本机（环境变量或 `~/.config/…` 文件），**不写进技能、工程、口播稿**，脚本也不打印：
  - 配音二选一：ElevenLabs（`ELEVENLABS_API_KEY` 或 `~/.config/elevenlabs/key`，配乐 music.py 也用它）；火山引擎豆包语音（`DOUBAO_API_KEY`，或 `DOUBAO_APP_ID`＋`DOUBAO_ACCESS_KEY`，或 `~/.config/doubao/key`）。
  - 素材：Pexels（`PEXELS_API_KEY` 或 `~/.config/pexels/key`，免费）。
- 机构名、栏目名在 `assets/brand/brand.json`，logo（反白、墨稿两张透明 PNG）放同一文件夹，换成你们自己的；仓库里带的是占位品牌「示例财富」。

## 流程（一次跑完，中间不停）

| 步 | 做什么 | 命令／产物 | 细节 |
|---|---|---|---|
| 0 | 选模板、建工程 | `python3 scripts/new_film.py "<项目目录>" --title 题目 --style F --lesson 03 --topic "FCN"` | 选模板看 references/07；项目放 `…/科普动效视频/编号-题目/`，不放桌面 |
| 1 | 文档 → 口播稿 | `work/vo/lines.json`：L01 固定为「示例财富 金融小课堂。今天讲：题目。」，L02 起一句话直接定义 | references/02 |
| 2 | 导演：定主物件和分镜 | 写在 `film.py` 开头注释里 | references/01、07 |
| 3 | 配音 | `eleven.py batch ../vo/lines.json -o ../vo/raw --voices ../vo/voices.json` 或 `doubao.py batch ../vo/lines.json -o ../vo/raw --speaker <音色ID>`；再 `voice.py --raw ../vo/raw --lines ../vo/lines.json --gaps ../vo/gaps.json --out ../om_src --lufs -15` | references/03；产出 voice.wav、timeline.json（逐字时间）、captions.json |
| 4 | 配乐 | `music.py plan` → `music.py gen` → `music.py duck --lift-from <落版秒>` | references/03 |
| 5 | B-roll | `pexels.py search "画面词"` 看预览拼图挑 → `pexels.py get <编号>` → `prep_broll.py` | references/04 |
| 6 | 建 OpenMotion 工程、导入 | `om.py create --work .. --title … --req …`；`om.py import --work .. --manifest ../import.json` | 产出 assets.json |
| 7 | 写分场景代码 | `film.py` → `out/index.html＋compositions/` | references/05、07；照 examples 的写法 |
| 8 | 检查 | `om.py stage`、`om.py lint`、`om.py check --at …`、`om.py snapshot` 看图 | references/06 |
| 9 | 存版本、导出 | `om.py save --work .. --dir ../out`；`om.py export --work .. --out ../../成片/…-v1.mp4` | 抽帧核对成片 |
| 10 | 交付 | 成片＋制作说明（文案改动、素材来源、可编辑工程地址） | references/06 |

## 硬规则

1. **标准片头**：每支都用 `std_intro()`：logo → 金融小课堂 → 第 NN 课 → 题目，接一句话直接定义。不用故事或悬念开场。落版用 `std_outro()`。
2. **一个主物件贯穿全片**：它的状态变化就是知识点本身（凭证的息票撕下＝付息；价格线冲过敲出旗＝提前敲出）。不做一页一页的 PPT 卡片。
3. **画面有颜色层次和物件感**：主色、品牌橙之外至少一种辅色（`P["sec"]`）；图形做成物件（票息券、带花饰边框的卡、观察旗、仪表盘、等轴测立体），卡片有投影，立体分明暗；字和数字只做标签。
4. **不用扫光**：扫光、扫描线、来回移动的窗光都不用，它们抢眼、影响看字。
5. **画面跟逐字时间走**：每个元素在说到那个词时出现（`at("L05", "票息")`），不按段落整块出。
6. **一屏一个意思**：标题、主图、最多 4 个短标签；字幕在 y 1330，内容在 y 300–1290，左右 72–1008。
7. **示意图标「示意」**：没有真实数据的柱子、曲线、比例都标「示意」。不编数字、不写收益承诺。
8. **落版带投教声明**：「本视频仅作投资者教育之用，不构成任何投资建议。投资涉及风险，请审慎决策。」面向专业投资者的产品再加一行提示（`std_outro(note=…)`）。
9. **音效无音高**：纸张、盖章、闷响、剪刀、气流、轻点（`gen_sfx.py` 合成）。不用提示音、警告音这类有音调的声音。
10. **B-roll 不出现可辨认的人脸和品牌**，调色交给 `broll()` 按模板处理，只做气氛和指代。
11. **每支片重推主物件**：复用的是模板外壳、方法和工具，不复用画面（不是每支都用债券凭证）。
12. **key 不进文件**：不写进技能、工程目录、口播稿或交付说明，也不在对话里打印。

## 参考

- references/01-导演与分镜.md：主物件怎么找、标准片头、颜色层次和物件感、场景怎么切
- references/02-口播稿.md：文档改口播的写法和合规改写
- references/03-声音.md：配音两个渠道、分段作曲、避让、音效
- references/04-B-roll.md：搜什么、怎么挑、怎么调色
- references/05-代码与视觉.md：filmkit／kp／styles 的用法、字体、版面、OpenMotion 写法上的坑
- references/06-检查与交付.md：检查项、审片清单、交付说明模板
- references/07-七套模板.md：怎么选模板，每套的外壳、物件画法、实拍处理和参考代码
- templates/：B–E 四套 15 秒样片源码（只抄物件画法）
- README.md：给同事的上手说明

## 版本记录

- v2.0（2026-12-03）：七套模板做成一行切换（`use_style`）；标准片头和落版组件；实拍按模板处理（`broll`）；新增豆包语音配音（`doubao.py`）、Pexels 检索（`pexels.py`）；安装脚本和离线自检；《债券》示例换成第二版。
- v1.0（2026-12-02）：从《债券投资入门》沉淀。工程脚手架、配音时间轴、分段配乐避让、B-roll 统一规格、分场景工具、检查导出。
