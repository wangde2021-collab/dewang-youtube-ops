# YouTube 频道状态（de wang @dewang-w4t，0 订阅冷启动）

更新：2026-12-28 20:06 CST 加速轮。已公开 3 条共 39 播放（日语售货机 33、英语售货机 6、日语猫站长 0），订阅仍 0。原 14 天慢节奏预计完不成「一周至少 +10 订阅」硬目标，本轮已加速：新增 V3 10 条强钩子新片全部上传定时，今晚起每天 4 条（V2+V3 英日各一）滚动公开。方向：Only in Japan 冷知识 Shorts，排除代码骨骼动画与游戏录屏挑战。字幕单语言：欧美版只英语、日本版只日语，单帧单语言。

## 当前发布状态（API 实查 2026-12-28T12:06Z）

- 频道订阅：0。OAuth 已完成（scopes: youtube.readonly + youtube.upload），无需登录介入。
- 已公开（3）：IaT1vjd9ihQ 日语售货机 33 播放；Fzz929TUZ18 英语售货机 6 播放；Tpg22kQW3ZU 日语猫站长 0 播放（今日 10:00Z 公开）。
- V2 待公开（7，排期未变，见下方拦截说明）：cat.en 12-29T00:00Z、snow.ja 12-29T10:00Z、snow.en 12-30T00:00Z、karaoke.ja 12-30T10:00Z、karaoke.en 12-31T00:00Z、tower.ja 12-31T10:00Z、tower.en 2027-01-01T00:00Z。
- V3 新增（10，全部 private+publishAt、处理 succeeded、过检 exit 0、目视抽帧通过）：06_shinkansen.ja aiNC8MRnrHs 12-28T12:15Z（今晚 21:15 JST）；06_shinkansen.en UoQRWl4NYDk 12-28T23:00Z；07_capsule.ja WyN7ERgGmjk 12-29T10:00Z；07_capsule.en Ym2_Jjkz9Ho 12-29T23:00Z；08_noodles.ja TOxB01t9zgA 12-30T10:00Z；08_noodles.en 0R6TmrDUYbk 12-30T23:00Z；09_toilet.ja l56T1SqitwU 12-31T10:00Z；09_toilet.en QoDvRs2Wz7c 12-31T23:00Z；10_pokemon.ja 1vN1V1vcQ_4 2027-01-01T10:00Z；10_pokemon.en Mps5zu0GlfU 2027-01-01T23:00Z。台账：output/v3/UPLOAD_RESULTS_V3.json。
- 自定义封面仍 403（频道无权限），V2/V3 封面 PNG 分别在 thumbnails/v2/、thumbnails/v3/，不阻塞发布。

## 本轮动作（加速）

- 判定：3 条公开仅 39 播放、0 订阅，14 天等待必然错过一周硬目标，立即加码试错，不等满 14 天。
- 新做 V3 五题材（英日各一，共 10 条，11.6–15.5 秒，更短、钩子前置、结尾回环 CTA）：新干线60年零死亡、胶囊酒店1979、方便面1958日本发明、温感马桶、宝可梦日本诞生3亿本。事实均已核查来源（nippon.com、Capsule Inn Osaka 官方、Nissin/日本政府在线、TOTO、Game Developer）。配图为 AI 原创生成，配音 edge-tts，字幕按实际配音时长重排对齐后重新打包，10 条质检无 FAIL 并目视抽帧（开头/中段/结尾）确认单语言字幕、无黑帧。
- V2 七条提前公开失败：videos.update 返回 403 insufficientPermissions——当前令牌只有 readonly+upload 作用域，无修改已传视频权限。故 V2 保持原排期（今晚起每天仍有 V2 公开），V3 与其叠加发力；如需改期须重新 OAuth 授权 youtube.force-ssl（属登录问题，届时才需用户介入）。
- 每日节奏（UTC）：10:00Z 日本版 ×2（V2+V3）、23:00–00:00Z 英语版 ×2（V2+V3），至 2027-01-01。

## 下轮判定（不等 14 天，按天滚动）

- 每天查已公开条的播放量排序：强题材（播放明显领先者）次日扩做同题材续集并前移排期；连续 2 天 0 播放的题材降权/换钩子。
- 一周（至 2027-01-04）订阅未达 +10：继续加批次、换更强题材/钩子、加密发布密度，自主决定，不汇报（登录问题除外）。
- 目标记录（2026-12-27）：一周最起码涨 10 个订阅；不足时自主调整方向、选题、钩子、时长、发布时间和批次节奏。
