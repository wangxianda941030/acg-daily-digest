# RSS 源清单

内置源在 `config/sources.json`，可自由增删。以下为实测状态（截至项目发布）。

## 游戏 · 国内

| 源 | URL | 状态 |
|---|---|---|
| 机核 | https://www.gcores.com/rss | ✅ 稳定 |
| 游研社 | https://www.yystv.cn/rss/feed | ✅ 稳定 |
| 触乐 | https://www.chuapp.com/feed | ✅ 稳定 |

## 游戏 · 海外

| 源 | URL | 状态 |
|---|---|---|
| PC Gamer | https://www.pcgamer.com/rss/ | ✅ 稳定 |
| GamesIndustry | https://www.gamesindustry.biz/feed | ✅ 稳定 |
| Rock Paper Shotgun | https://www.rockpapershotgun.com/feed | ✅ 稳定 |
| Nintendo Life | https://www.nintendolife.com/feeds/latest | ✅ 稳定 |
| Eurogamer | https://www.eurogamer.net/feed | ⚠️ 偶发超时（脚本自动跳过） |

## 动画 · 海外（日漫 / Netflix）

| 源 | URL | 状态 |
|---|---|---|
| Anime News Network | https://www.animenewsnetwork.com/all/rss.xml | ✅ 稳定（量大） |
| ANN Newsroom | https://www.animenewsnetwork.com/newsroom/rss.xml | ✅ 稳定 |
| Crunchyroll | https://www.crunchyroll.com/rss/anime | ✅ 稳定 |
| Otaku USA | https://otakuusamagazine.com/feed/ | ✅ 稳定 |
| MyAnimeList | https://myanimelist.net/rss/news.xml | ✅ 稳定 |
| Anime Corner | https://animecorner.me/feed/ | ✅ 稳定 |
| What's on Netflix | https://www.whats-on-netflix.com/feed/ | ✅ 综合源，`anime_only` 过滤 |

## 动画 · 国内（⚠️ 无稳定 RSS）

国内二次元资讯主要在 B站 / 微博 / 公众号 / App，属于封闭生态，没有可稳定订阅的公开 RSS。
本项目对国产动画采用**联网搜索兜底**（见 README「打分怎么做」），关键词示例：

- 国产动画 新番定档
- 国漫 备案 立项
- 腾讯视频 / B站 国创动画 发布
- 国产动画电影 票房

> 若你有可用的国内动画 RSS 源，欢迎提 PR 补充到本表。

## 已知不可用（反爬 / 无 RSS，仅记录避免重复踩坑）

Kotaku、Polygon、Siliconera（403 / 断连）、动漫之家、ACGdoge、Anitama（域名/协议问题）、B站番剧（需 RSSHub 自建）。
