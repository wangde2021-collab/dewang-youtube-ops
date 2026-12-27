# 视频开发环境清单（youtube-ops）

更新：2026-12-27。本文件只记录工具与环境状态，不含任何正式视频制作。
复检命令：`python3 scripts/check_env.py`（冒烟测试只写 /tmp，自动清理）。

## 目录

- `scripts/` — 探录脚本 `probe_games.py`、环境检查 `check_env.py`
- `scripts/prepublish_check.py` — 发布前质检门（ffprobe 参数核对、抽帧、字幕/封面检查，报告写入 `output/review/<clip>/`）
- `scripts/package_video.py` — 按受众单语言包装（`--lang en` 欧美英语版 / `--lang ja` 日本日语版，1080×1920 母版、响度归一、淡入淡出；校验字幕语言，不符直接报错）
- `PUBLISH_CHECKLIST.md` — 发布前自检清单（参数门 + 目视审核 + 文案审核，全部通过才上传）
- `templates/package.spec.json` — 高质量包装模板（1080×1920 母版、响度、字幕安全区、禁止项）
- `assets/` — 素材（当前空，仅 .gitkeep）
- `raw/` — 探录截图与 webm（`probe_*.png`、`probe/`），另有弃用的 `frames_skel/` 帧序列
- `output/` — 成片（当前仅弃用的 `skeleton-test.mp4`，不沿用）
- `thumbnails/` — 封面（当前空）
- `.env` — API key，权限 600，已被 `.gitignore` 排除，禁止提交 GitHub；`.env.example` 为模板
- `requirements.txt` — Python 依赖锁定清单
- `STATUS.md` — 频道方向与当前停点

## 系统工具

| 工具 | 版本 | 说明 |
|---|---|---|
| ffmpeg / ffprobe | 6.1.1 | 含 drawtext、subtitles/ass、loudnorm、fade/xfade、zoompan、libx264、aac |
| Chromium（系统） | 151.0.7922.34 | `/usr/bin/chromium`，Playwright 录屏用（已验证可用） |
| gh（connector） | 2.107.0 | 已登录 `wangde2021-collab`；用 `"$MANUS_CONFIG_HOME/connectors/github/gh"` 调用 connector 版 |
| git | 已装 | 本目录尚未 `git init`；`xingya-academy` 仓库完好（12 款游戏，main 分支） |
| Node / npm | v24.22.1 / 11.19.1 | |
| yt-dlp | 2026.12.12 | 含 Douyin 提取器（抖音素材下载）和 youtube 提取器 |

## Python（3.12.3，解释器 /opt/manus/python/bin/python3）

moviepy 2.2.1、opencv-python-headless 5.1.0.95、Pillow 11.3.0、playwright 1.62.0、
yt-dlp 2026.12.12、openai 3.69.1、requests 2.34.2、numpy 2.5.3、imageio 2.39.0、
imageio-ffmpeg 0.8.2、proglog 0.1.12、tqdm 4.70.1，以及本次新装的 edge-tts 7.4.3
（英日配音）、python-dotenv 1.2.4。完整版本见 `requirements.txt`。

注：pip 元数据为 moviepy 2.2.1；直接 `import moviepy; moviepy.__version__` 显示 2.1.2，属包内常量滞后，以 pip 版本为准。

## 字体（英日字幕/封面必需）

- 英文：DejaVu Sans、Liberation Sans
- 日文/中文：`/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc`
  （Pillow 打开时 index 0 = JP 粗体，index 2 = SC 粗体；Regular/Medium 同文件同索引）
- 已实测渲染「レベル挑戦！」「通关挑战」正常

## 录制与素材来源

- 游戏素材：`/workspace/xingya-academy/games/` 共 12 款（bee/brick/bubble/down/frog/match/mines/mole/pacman/snake/tetris/zuma），540×960 竖屏静态 HTML
- 探录：`scripts/probe_games.py` 用 Playwright + 系统 Chromium，viewport 540×960、deviceScaleFactor 2、record_video 输出 webm；已知需先点底部开始按钮才进玩法，正式录制时处理
- 抖音素材：本地 yt-dlp 的 Douyin 提取器下载，无单独抖音 connector
- 配音：edge-tts（en-US-AriaNeural 已验证；日文可用 ja-JP-NanamiNeural 等），后续按英日为主、中文次要选音色

## 连接器

- GitHub connector：已启用（gh wrapper 已登录 wangde2021-collab）
- Google Workspace connector：已启用（据上游记录，本次未调用验证）
- YouTube 上传：未登录、未上传；登录/验证码等环节须用户本人完成，恢复制作时再处理

## 约束（本步已遵守）

只搭工具与环境，不录制/剪辑正式视频，不上传发布；弃用代码骨骼动画；`.env` 不回显明文、不提交 GitHub。
每条片发布前必须过质检门并目视审核（见 `PUBLISH_CHECKLIST.md`），不合格不发。
字幕按受众分版本、同一帧只出现一种语言：针对欧美出英语版（`--lang en` + `<clip>.en.srt`），针对日本出日语版（`--lang ja` + `<clip>.ja.srt`），禁止双语同屏；包装脚本与质检脚本（`--expect-lang`）都会拦下语言不符或双语同条的字幕。
