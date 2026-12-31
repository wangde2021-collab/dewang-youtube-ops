# YouTube 频道状态（de wang @dewang-w4t，0 订阅冷启动）
更新：2026-12-31 21:26 CST（13:26Z）。订阅 2，短期目标已完成 2/10，缺口 8（判定点 2027-01-04）。目标口径见 STRATEGY_GOALS.md（短期 ≥10 / 中期先 100 验证系列 / 长期 1000 变现门槛+观看时长）。API 实查（补传前）：总上传 40 条（公开 16 + 定时 24），视频口径总播放 2,167。播放：07_capsule.ja WyN7ERgGmjk 1244、06_shinkansen.ja aiNC8MRnrHs 299、03_snow.ja K0IyNydTCAk 230、04_karaoke.ja pBE8WxKAXY0 208、01_vending.ja IaT1vjd9ihQ 61、07_capsule.en Ym2_Jjkz9Ho 38、08_noodles.ja TOxB01t9zgA 36、01_vending.en Fzz929TUZ18 18、03_snow.en w4Md32Hxhx8 20、08_noodles.en 0R6TmrDUYbk 7、02_cat.en 3 / 02_cat.ja 1、14_capsule2.ja/en 各 1、06_shinkansen.en 0。方向：Only in Japan 冷知识 Shorts，排除代码骨骼动画与游戏录屏挑战。字幕单语言：欧美版只英语、日本版只日语，日语主攻英语小测。V8 补传成功 4 条（21:26Z 后）：21_snow2.ja FbSxpGhbhuU、21_snow2.en V8Gq2HxGTGc、22_shinkansen5.ja 3IKOO7Z0Jj0、22_shinkansen5.en 9arUBsofHrU，均 processing succeeded、private+scheduled（2027-01-05/06），封面 403 为频道手机验证门槛（非阻塞）。总上传现 44 条（公开 16 + 定时 28）。本轮静默：V8 清零，不生成扩权链接、不打扰用户。
## 本轮（2026-12-30 22:35–22:55 CST）：限额重置补传 + 强续集提前 + V8 新批 + 策略落盘
- **补传清零（V6+V7 共 8 条）：** 太平洋午夜重置后 V6 2 条（16_shinkansen3 ja nFUdmzDALLE / en WjWoUc1Bga8）、V7 6 条（17_capsule3 Qqf0EvR_HwI/Lkvecob6vmo、18_shinkansen4 _NnHkIyi0QM/pGDtIjQuUl0、19_vending3 9O5c1U4Iq0g/Y4fKCra_RF0）全部上传成功、processing succeeded，封面仍 403（手机验证门槛）。台账 output/v6/UPLOAD_RESULTS_V6.json、output/v7/UPLOAD_RESULTS_V7.json 已更新。
- **改期 23 条（强提前、弱后移，已回读核验）：** capsule3 → 12-31、shinkansen3 → 01-01、shinkansen4 → 01-02、vending2 → 01-03、vending3 → 01-04（判定日前全部上新）；toilet/tower/pokemon/baggage/sushi/shinkansen2 后移 01-08~01-13，karaoke.en（仅 12 播放）后移 01-14。16_shinkansen3 英日简介已升级为系列追更 CTA（HTTP 200）；capsule2 英日简介回读确认含「前回1000回再生」系列钩子。明细 output/logs/reschedule_20261230.json。
- **V8 新批次（胜出题材续集）：** 20_capsule4（第4弾）、21_snow2（雪猿 Part 2）、22_shinkansen5（遅れない理由），英日共 6 条，原创 AI 图 assets/v8_raw/，脚本 scripts/produce_v8_batch.py。封面初检 >2MB 已压缩至 720×1280（904–1172KB）后复检；6 条全部 `prepublish_check.py --confirm-visual` exit 0（READY TO PUBLISH），目视确认日语版首帧大字钩子+单语言字幕、无黑帧。报告 output/review/<clip>/report.md。
- **V8 上传：** capsule4 ja zaUKnQ_3_6U / en sGBRLOHkpSg 已上传定时 01-04；snow2+shinkansen5 共 4 条触及当日 10 条上限 `uploadLimitExceeded`，已如实入队（台账 output/v8/UPLOAD_RESULTS_V8.json），下个太平洋午夜后补传，排期 01-05/01-06。scripts/upload_v8_batch.py 可直接重跑（已传自动 skip）。
- **策略文件：** STRATEGY_GOALS.md 已新建（短期/中期/长期目标、每周复盘、砍留标准、限额约束）。
## 当前排期（API 实查 publishAt，UTC；日语 10:00Z=19:00 JST，英语 23:00Z=18:00 ET）
- 12-30 23:00：capsule2.en、noodles.en。
- 12-31：capsule3 ja/en。
- 01-01：shinkansen3 ja/en。
- 01-02：shinkansen4 ja/en。
- 01-03：vending2 ja/en。
- 01-04：vending3 ja/en + capsule4 ja/en（判定日）。
- 01-05：snow2 ja/en（待补传）；01-06：shinkansen5 ja/en（待补传）。
- 01-08~01-14：toilet、tower、pokemon、baggage、sushi、shinkansen2、karaoke.en（弱题材后移）。
## 登录类配合（仅此一项需用户本人）
- YouTube Studio 设置→频道→功能资格→中间功能→验证电话号码：解锁自定义封面（当前全部封面 403）。扩权 OAuth 已完成（token_v6.json），无需再点链接；原 token.json 保留不动。
- 频道简介建议文案（Studio 手动填）：Only in Japan?! 🚀 毎日、日本だけの驚きを15秒で。/ A surprising Japan fact in 15 seconds, every day. カプセルホテル・新幹線・自販機…フォローして続きを見てね。
## 下个判定点
- 下个太平洋午夜（2026-12-31 08:00Z 起）先补传 V8 余下 4 条验限额恢复；看 capsule2/capsule3 首日播放与订阅转化。
- 2027-01-02 中检：订阅仍 ≤2 则加密胶囊/新干线日语日更并强化钩子；2027-01-04 为 +10 订阅硬目标判定点，当前缺口 8。
