# YouTube 频道状态（de wang @dewang-w4t，0 订阅，冷启动）

更新：2026-12-27。用户要求先暂停制作，等后续指示再恢复。未上传、未发布任何内容。

## 已定方向（用户授权自主决定、试错，目标涨粉）

- 弃用代码骨骼动画（用户认为难看、浪费时间）。旧测试片 `/workspace/youtube-ops/output/skeleton-test.mp4` 不再沿用，仅留存未删。
- 改用已有的竖屏教育小游戏实机录屏做 YouTube Shorts：素材在 `/workspace/xingya-academy/games/`（mole/frog/pacman/zuma/snake 等 12 款，纯静态 HTML，540×960 竖屏可直接录制），GitHub 仓库 `wangde2021-collab/xingya-academy`、`douyin-xiaozhan`。
- 选题打法（Shorts 冷启动）：15–30 秒挑战型短片，前 3 秒给钩子（如“Can you beat level 1?”），争取高完播与重播；题材一致便于算法定位受众。抖音素材可用本地 yt-dlp（2026.12.12，支持 Douyin）下载，GitHub connector 已启用。
- 语言：标题/简介/字幕/封面文案以英文和日文为主，中文为次要辅助（用户认为中文受众太小）。

## 当前停点

- 已完成：竞品/算法调研；用 Playwright + 系统 Chromium 探录 5 款游戏（mole、frog、pacman、zuma、snake）的开始页与点击后画面，截图在 `/workspace/youtube-ops/raw/probe_*.png`，探录 webm 在 `/workspace/youtube-ops/raw/probe/`，脚本 `/workspace/youtube-ops/scripts/probe_games.py`。
- 探录发现：点击后停留在开始页（需点底部开始按钮才进玩法），正式录制前需处理“开始”点击；游戏画面中文 UI 为主，英文/日文文案需靠后期字幕与标题补（或后续做英日版游戏页）。
- 未开始：正式样片录制、剪辑、配音、封面、上传。本地静态服务器已停。

## 待用户指示

- 恢复制作时先做哪款游戏的样片、是否需要英日双语字幕版、是否登录 YouTube 上传（登录/验证码等由用户本人完成）。
