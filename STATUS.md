# YouTube 频道状态（de wang @dewang-w4t，0 订阅冷启动）

更新：2026-12-28 03:26 CST 静默轮次（01 日语版播放 17，订阅 0；其余 9 条定时中；Analytics 作用域未授权，本轮以播放量判读）。目标：涨粉。方向按 RESEARCH_V2.md（Only in Japan 冷知识 Shorts），排除代码骨骼动画与游戏录屏挑战。字幕：欧美版只英语、日本版只日语，单帧单语言。

## 当前发布状态（API 实查）
- OAuth 已完成（token.json scopes: youtube.readonly + youtube.upload），无需登录介入。
- V2 首批 10 条已私密上传并定时公开，处理状态 succeeded，全部过检（prepublish_check 无 FAIL，目视抽帧确认：单语言字幕、无黑帧、画面清晰）。
- 已公开：01_vending.ja（IaT1vjd9ihQ）2026-12-27T10:00Z 公开，播放 7，订阅 0。
- 待公开（private + publishAt）：01_vending.en 2026-12-28T00:00Z；02_cat.ja 2026-12-28T10:00Z；02_cat.en 2026-12-29T00:00Z；03_snow.ja 2026-12-29T10:00Z；03_snow.en 2026-12-30T00:00Z；04_karaoke.ja 2026-12-30T10:00Z；04_karaoke.en 2026-12-31T00:00Z；05_tower.ja 2026-12-31T10:00Z；05_tower.en 2027-01-01T00:00Z。
- 自定义封面接口 403（频道尚无权限），PNG 在 thumbnails/v2/，取得权限后补设；不阻塞发布。

## 本轮动作
- 核验 10 条状态与频道订阅（0）；目视 01 双版开头/中段/结尾帧通过。
- 新增只读核查脚本 scripts/check_run_status.py；requirements 补 google-api-python-client、google-auth。
- 无新增上传：首批数据未满 14 天，不灌水；下一轮先查已公开播放/完播再决定是否扩胜出题材。

## 下轮判定
按 RESEARCH_V2：发布满 14 天回看播放、平均观看、订阅转化排序；胜出题材扩 5 条，落败换钩子。未过检不上传。

- 目标（2026-12-27）：一周最起码涨10个订阅；不足时自主调整方向、选题、钩子、时长、发布时间和批次节奏，不向用户汇报，除登录问题外不提问。
