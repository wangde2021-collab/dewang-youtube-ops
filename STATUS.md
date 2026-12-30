# YouTube 频道状态（de wang @dewang-w4t，0 订阅冷启动）
更新：2026-12-30 19:26 CST（11:26Z）。订阅 1，一周 +10 目标已完成 1/10，缺口 9（判定点 2027-01-04，提速中）。API 实查：总上传 30 条（公开 12 + 定时 18；今日 karaoke.ja、capsule2.ja 已到点公开）。播放：07_capsule.ja WyN7ERgGmjk 1018（强领先）、06_shinkansen.ja aiNC8MRnrHs 291（+27）、03_snow.ja K0IyNydTCAk 131（+47 续升）、01_vending.ja IaT1vjd9ihQ 60、01_vending.en Fzz929TUZ18 17、04_karaoke.ja pBE8WxKAXY0 12（新公开）、07_capsule.en Ym2_Jjkz9Ho 10、03_snow.en w4Md32Hxhx8 7、02_cat.en 6dw7O-6tlnQ 2、02_cat.ja Tpg22kQW3ZU 2、14_capsule2.ja 2ah9-jyWDy4 0（刚公开）、06_shinkansen.en UoQRWl4NYDk 0。方向：Only in Japan 冷知识 Shorts，排除代码骨骼动画与游戏录屏挑战。字幕单语言：欧美版只英语、日本版只日语。扩权 token_v6 已生效；待传 8 条（V6 2 + V7 6）仍限额锁定（09:26Z 已过原估 08:00Z 仍锁，下个太平洋午夜后补传）。本轮静默：仅查数与回填，不生成扩权链接、不打扰用户。
## 本轮（扩权后首轮）：转化修复 + 提前续集 + V7 系列追更
- **扩权已生效**：token_v6.json scopes 含 youtube 全管理 + yt-analytics.readonly + youtube.readonly + youtube.upload，含 refresh_token；原 token.json 未动。Analytics API 实测 200（近28天 totals 32 播放，口径滞后；单视频明细仅返回2条旧视频，暂以 videos.statistics 为准）。
- **封面仍 403（频道门槛，非登录权限）**：用新令牌对 2ah9-jyWDy4 试设封面仍 `forbidden: doesn't have permissions to upload and set custom video thumbnails`。需频道所有者本人在 Studio 完成手机验证（中间功能）解锁，与本次 OAuth 扩权无关。
- **转化修复（已上线）**：1000 播放 → 0 订阅是当前最大缺口。本轮用新权限给 6 条已公开视频简介加系列追更 CTA（每日更新理由 + 下集预告）：WyN7ERgGmjk、aiNC8MRnrHs、IaT1vjd9ihQ、Fzz929TUZ18、Ym2_Jjkz9Ho、K0IyNydTCAk，全部 200 OK。频道简介 API 更新 400（snippet 受限），需 Studio 手动填写，建议文案已存本文件下方。
- **提前最强续集**：capsule2 英日从 01-05 提前到 2026-12-30T11:00Z（ja 2ah9-jyWDy4）/ 23:00Z（en O1aAGZngKIg），简介同步加「前回1000回再生」系列钩子，API 复核 private+定时一致。
- **限额仍锁**：01:01Z 补传 16_shinkansen3 英日、01:13Z 上传 V7 六条均 `uploadLimitExceeded`；17:26Z（已过原估 08:00Z）再试 V6 2 条仍 `uploadLimitExceeded`，说明重置口径非 08:00Z 或当日已满 10 条含失败计数，按队列等下个太平洋午夜后逐条补传：V6 2 条（16_shinkansen3 → 01-07）+ V7 6 条（17_capsule3/18_shinkansen4/19_vending3 → 01-07/08/09），共 8 条待传，台账已记 error 不假装已传。
- **V7 新批次（系列追更）**：17_capsule3（Part 3）、18_shinkansen4（Part 2）、19_vending3（Part 2），英日共 6 条，结尾统一「明日大公開 + フォローしてね / Follow for part 2」。全部过 `prepublish_check.py --confirm-visual` exit 0（封面已压至 720×1280 <2MB，19_vending3.en 音量峰值已限幅修复；目视抽帧确认首帧大字+单语言字幕）。台账 output/v7/UPLOAD_RESULTS_V7.json。
## 当前排期（API 实查 publishAt）
- 今日公开：capsule2.ja 12-30T11:00Z、capsule2.en 12-30T23:00Z（原 01-05）；另有 noodles.ja/karaoke.ja 12-30T10:00Z、noodles.en 12-30T23:00Z、karaoke.en 12-31T00:00Z。
- 后续：12-31 toilet/tower、01-01 pokemon、01-02 baggage、01-03 sushi、01-04 shinkansen2、01-06 vending2、01-07 shinkansen3（待传）+ capsule3（待传）。
## 登录类配合（仅此一项需用户本人）
- YouTube Studio 设置→频道→功能资格→中间功能→验证电话号码：解锁自定义封面（当前全部封面 403）。扩权 OAuth 已完成，无需再点链接。
- 频道简介建议文案（Studio 手动填）：Only in Japan?! 🚀 毎日、日本だけの驚きを15秒で。/ A surprising Japan fact in 15 seconds, every day. カプセルホテル・新幹線・自販機…フォローして続きを見てね。
## 下个判定点
- 下个太平洋午夜重置后补传 8 条（先 V6 2 条验限额恢复，再 V7 6 条）；看 capsule2 今日首日播放与订阅转化；2027-01-04 为 +10 订阅硬目标判定点，缺口 9。若届时仍低位，下批继续系列追更并加密强题材（胶囊>新干线>售货机）日更。
