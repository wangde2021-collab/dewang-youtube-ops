# YouTube 频道状态（de wang @dewang-w4t，0 订阅冷启动）

更新：2026-12-29 19:26 CST。订阅仍 0。API 实查（11:26Z）：已公开 7 条共 480 播放——07_capsule.ja 220/2（新领先）、06_shinkansen.ja 189/5、01_vending.ja 55/1、01_vending.en 14/1、02_cat.en 1、02_cat.ja 0、06_shinkansen.en 0；其余 13 条定时中。V4+V5 共 6 条已过检待传，uploadLimitExceeded 仍持续，下轮继续重试。方向：Only in Japan 冷知识 Shorts，排除代码骨骼动画与游戏录屏挑战。字幕单语言：欧美版只英语、日本版只日语。

## V4 本轮（已过检，未上传：平台上传限额）

- 新做 2 题材 × 英日 = 4 条：11_baggage（机场行李从不丢失）、12_sushi（回转寿司），11–14 秒，钩子前置，结尾单语言 CTA。AI 原创竖图 assets/v4_raw/，配音 edge-tts，字幕 assets/v4/*.srt，封面 thumbnails/v4/*.png（720×1280，≤2MB）。
- 质检：prepublish_check 四条均 READY（exit 0，--confirm-visual）；已目视开头/中段/结尾帧 + 封面，画面与题材匹配、单语言字幕可读、无黑帧。仅响度等 WARN，无 FAIL。
- 上传：scripts/upload_v4_batch.py 四条均被平台拒绝 `uploadLimitExceeded`（未达每日上传上限），无 video_id、未发布。台账 output/v4/UPLOAD_RESULTS_V4.json。成片保留 output/v4/*.mp4，下轮（次日限额重置后）直接重跑该脚本上传，排期顺延至 V3 之后：11_jp 2026-12-29T10:00Z、11_en 12-29T23:00Z、12_jp 12-30T10:00Z、12_en 12-30T23:00Z（若已过期，上传脚本按过去时间处理则需改到未来档位再传）。
- 封面：自定义封面 API 仍 403（频道无权限），PNG 已存 thumbnails/v4/，不阻塞。

## 当前发布状态(API 实查 2026-12-29T11:26Z)

- 订阅 0；OAuth 正常（readonly+upload），无需登录介入。
- 已公开（4）：aiNC8MRnrHs 06_shinkansen.ja 84/3赞；IaT1vjd9ihQ 01_vending.ja 33/1；Fzz929TUZ18 01_vending.en 9；Tpg22kQW3ZU 02_cat.ja 0。
- 定时 private（16）：V2 cat.en 12-29T00:00Z、snow.ja 12-29T10:00Z、snow.en 12-30T00:00Z、karaoke.ja 12-30T10:00Z、karaoke.en 12-31T00:00Z、tower.ja 12-31T10:00Z、tower.en 2027-01-01T00:00Z；V3 shinkansen.en 12-28T23:00Z、capsule.ja 12-29T10:00Z、capsule.en 12-29T23:00Z、noodles.ja 12-30T10:00Z、noodles.en 12-30T23:00Z、toilet.ja 12-31T10:00Z、toilet.en 12-31T23:00Z、pokemon.ja 2027-01-01T10:00Z、pokemon.en 2027-01-01T23:00Z。台账：output/v2/UPLOAD_RESULTS_V2.json、output/v3/UPLOAD_RESULTS_V3.json。
- V2 提前公开仍被 403 拦截（令牌无 modify 作用域），保持原排期；不为此打扰用户（除非改期成为唯一加速手段且需重新 OAuth）。

## 下轮判定（按天滚动，不等 14 天）

- 先重跑 scripts/upload_v4_batch.py 与 scripts/upload_v5_batch.py（限额重置后，排期已顺延：V4 2027-01-02/03、V5 2027-01-04）；失败则记录原因次日再试，不假装已上传。V5 为新干线强题材续集（平均延误<1分钟），已过检 exit 0 并目视确认。
- 每天查公开条播放排序：强题材（新干线日语当前领先）续做同题材并前移；连续 2 天 0 播放题材降权/换钩子。02_cat.ja 公开首日 0 播放，观察至 12-30 再定去留。
- 一周硬目标：至 2027-01-04 至少 +10 订阅。当前 0，未达预期时立即加批次、换钩子/题材/发布时间、砍弱留强，自主决定。
