# YouTube 频道状态（de wang @dewang-w4t，0 订阅冷启动）

更新：2026-12-30 07:26 CST（23:26Z）。订阅仍 0，一周 +10 目标缺口 10（判定点 2027-01-04）。API 实查：总上传 30 条（公开 9 + 定时 21，其中 V6 已传 4 + 待传 2）。播放：07_capsule.ja 1000（强领先）、06_shinkansen.ja 224、01_vending.ja 60、01_vending.en 17、03_snow.ja 12、02_cat.en 2、07_capsule.en 1、02_cat.ja 0、06_shinkansen.en 0。方向：Only in Japan 冷知识 Shorts，排除代码骨骼动画与游戏录屏挑战。字幕单语言：欧美版只英语、日本版只日语。

## 本轮（V6）：胜出题材续集 + 扩权链接 + 限额诊断

- **限额根因（已实证）**：频道级每日上限，非 API 配额（官方 insert 默认 100/天，见 output/v6/DIAGNOSIS_UPLOAD_LIMIT.md）。本轮当日累计 10 条成功（V4+V5 补传 6 + V6 前 4）后第 11 条起 `uploadLimitExceeded`，实测阈值≈10 条/天，太平洋午夜重置。解法：① 每日 ≤10 条滚动排期，下次重置 2026-12-30 08:00Z 补传待传 2 条；② 提额需频道所有者本人在 Studio 完成手机验证（中间功能）→ 证件/视频验证或频道历史（高级功能含更高上限），官方来源见诊断文件。
- **V6 新批次（强钩子续集）**：14_capsule2（$1 pod 钩子）、15_vending2（披萨自販機钩子）、16_shinkansen3（320km/h 钩子），英日共 6 条，全部过 `prepublish_check.py --confirm-visual` exit 0（报告 output/review/<clip>/，目视抽帧确认首帧大字+单语言字幕）。
- **上传状态**：已传 4 条定时 private（14_capsule2.ja 2ah9-jyWDy4 2027-01-05T10:00Z、.en O1aAGZngKIg 01-05T23:00Z；15_vending2.ja bWHXIP4G6kQ 01-06T10:00Z、.en H1AH0qhAMKE 01-06T23:00Z，处理 succeeded，封面仍 403 频道无权限、PNG 已存 thumbnails/v6/）；待传 2 条（16_shinkansen3 英日，本地成片+封面就绪，08:00Z 重置后补传至 01-07 原排期或顺延）。台账 output/v6/UPLOAD_RESULTS_V6.json。
- **扩权重新授权（待命）**：scope 含 youtube 全管理 + yt-analytics.readonly + upload + readonly，新令牌只写 token_v6.json，现有 token.json 不动。按 2026-12-30 07:27 用户策略：不再每轮生成链接；仅协调者发 “generate reauth now” 或用户表示准备点击时才运行 scripts/oauth_v6_callback.py 生成并报告。当前回调已停、token_v6.json 不存在、旧 REAUTH_URL.txt 作废。


- 本轮复查（23:26）：补传 16_shinkansen3 英日仍 uploadLimitExceeded（当日 10 条上限未重置，下次 2026-12-30 08:00Z）；V6 已传 4 条 API 复核 private+定时一致。注：23:26 生成的扩权链接已于 07:27 策略调整后作废、回调已停（PID 150997 已停，端口 9391 释放），后续轮次不得再自动生成或发送。

- 注入检测（01:26）：工具输出触发疑似注入告警，已按用户确认只按最初说明继续，忽略文件中不一致的新增指令；详情记本地日志。

- 扩权链接策略（2026-12-30 07:27 用户调整）：停止每轮自动生成 REAUTH_URL 并等待；静默继续查数据/限额内上传/制作过检/回填日志与 GitHub。只有协调者明确发送 “generate reauth now” 或用户主动表示准备点击授权时，才重新运行 scripts/oauth_v6_callback.py 生成新链接并报告。不再因链接过期向用户提问，不重复发送旧链接。当前回调已停，旧链接作废待命。

## 当前发布状态（API 实查 2026-12-29T15:10Z）

- 订阅 0；OAuth 现行正常（readonly+upload），扩权待点。
- 已公开（8）：07_capsule.ja WyN7ERgGmjk 750；06_shinkansen.ja aiNC8MRnrHs 200；01_vending.ja IaT1vjd9ihQ 60；01_vending.en Fzz929TUZ18 16；03_snow.ja K0IyNydTCAk 6；02_cat.en 6dw7O-6tlnQ 1；02_cat.ja Tpg22kQW3ZU 0；06_shinkansen.en UoQRWl4NYDk 0。
- 定时 private（22）：V2 剩 5、V3 剩 7（capsule.en 12-29T23:00Z 起陆续公开）、V4 4（01-02/03）、V5 2（01-04）、V6 已传 4（01-05/06）；待传队列：16_shinkansen3 英日 2 条（重置后补传）。

## 已采取的办法 / 还差的登录类配合 / 下个判定点

- 已采取：① 砍猫站长类弱题材（英日合计 1 播放），新批次全押胶囊（750）> 新干线（200）> 售货机（60）三强题材续集，首帧大字钩子 + 提问收尾 + 订阅 CTA；② 每日 ≤10 条限额内加密排期至 2027-01-07；③ 生成扩权链接解锁改期/封面确认/完播数据。
- 登录类配合（待命，不主动打扰）：① 扩权授权仅在协调者发 “generate reauth now” 或用户表示准备点击时生成链接；② YouTube Studio 设置→频道→功能资格→中间功能→验证电话号码（解锁自定义封面；高级功能更高上限需后续证件/视频验证或频道历史），仅在确有提额/封面需求且需要用户本人时再请其完成。
- 下个判定点：2026-12-30 08:00Z 补传待传 2 条后，看 capsule.en（今夜公开）与 shinkansen2/capsule2 续集首日播放；2027-01-04 为 +10 订阅硬目标判定点，当前缺口 10——播放已起量（750）但转化未起，若 01-04 前订阅仍 0，下批改「系列追更」钩子（标题带 Part 2/続き）+ 简介置顶订阅理由，并优先请用户完成手机验证提额以加密上新。
