# 🎮 ACG Daily Digest · 动漫游戏行业资讯日报

> 每天自动从中外游戏 / 动画行业 RSS 源抓取资讯，按 5 个维度打分筛选，把最值得关注的选题整理进飞书多维表格。为**游戏 / 动画 / 二次元领域的内容创作者、行业观察者、自媒体**打造的每日选题引擎。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)

---

## ✨ 这是什么

一条 **RSS 订阅 → 打分筛选 → 飞书入库** 的资讯流水线：

```
中外游戏/动画 RSS 源  ┐
国产动画搜索兜底      ├─→  去重清洗  →  5维打分  →  筛掉低分  →  选题卡  →  飞书多维表格
(日漫 / Netflix)     ┘
```

- **不是简单复述新闻**，而是帮你判断「哪条值得做成视频 / 深度关注」。
- 覆盖 **国内 + 海外**、**游戏 + 动画** 四个象限，每条自动打上领域 / 地区标签。
- 国产动画没有公开 RSS，用**联网搜索兜底**补齐（国漫定档 / 备案 / 票房）。
- 结果直接进**飞书多维表格**，可按领域 / 地区 / 分数筛选排序，也可导出 CSV 自用。

## 📸 效果预览

写入飞书表后的字段：

| 标题 | 领域 | 地区 | 来源 | 总分 | 为什么值得做 | 可以从哪些角度切入 | 是否过线 | 日期 |
|---|---|---|---|--:|---|---|---|---|
| Xbox下周大清洗：多家工作室或关停… | 游戏 | 海外 | PC Gamer | 44 | 微软战略转向收缩的信号… | 1) …; 2) …; 3) … | 是 | 2026-07-01 |
| 追光《三国·争洛阳》押注国产动画宇宙 | 动画 | 国内 | 央视新闻 | 39 | 从单片爆款转向系列化… | 1) …; 2) …; 3) … | 是 | 2026-07-01 |

---

## 🚀 快速开始

### 0. 前置要求

- **Python 3.9+**（仅用标准库，无需装任何 pip 包）
- **飞书账号** + **飞书 CLI**（用于写入多维表格）

### 1. 克隆项目

```bash
git clone https://github.com/wangxianda941030/acg-daily-digest.git
cd acg-daily-digest
```

### 2. 安装并授权飞书 CLI

详见 [docs/feishu-setup.md](./docs/feishu-setup.md)。简版：

```bash
npm install -g @larksuite/cli          # 需要 Node.js
lark-cli config init --new             # 浏览器里创建飞书应用
lark-cli auth login --recommend        # 浏览器里授权（勾选多维表格 base 权限）
lark-cli auth status                   # 验证
```

### 3. 准备配置

```bash
cp config/config.example.json config/config.json
```

`config.json` 已被 `.gitignore` 忽略，放心填。字段说明见 [配置详解](#-配置详解)。

### 4. 一键创建飞书表

```bash
python -m acgdaily setup-base
```

会自动创建「动漫游戏资讯库」多维表格、配好全部字段，并把 `base_token` / `table_id` 回填进 `config.json`。跑完给你一个表格链接。

### 5. 抓取 + 打分 + 写入

```bash
# ① 抓取原料
python -m acgdaily fetch

# ② 打分（把 out/acg_YYYY-MM-DD.md 交给 AI 按 5 维打分，产出 out/scored.json）
#    —— 见下方「打分怎么做」

# ③ 生成选题卡
python -m acgdaily build

# ④ 写入飞书（自动去重）
python -m acgdaily push
```

---

## 🧠 打分怎么做（核心设计）

**打分是这套工具的灵魂，故意交给「人 / AI」而不是脚本**——因为「有没有戏剧冲突」「普通观众会不会关心」这类判断，靠关键词匹配做不到，必须读懂内容。

流程：`fetch` 后会生成 `out/acg_YYYY-MM-DD.md`（带编号的资讯清单）。把它连同下面这段提示词一起发给任意 AI（本项目就是为「AI Agent + 本地脚本」协作设计的）：

<details>
<summary>点开：打分提示词模板</summary>

```
请对以下动漫游戏资讯逐条按 5 个维度打分，每项 0-10 分，总分 50：
1. 热度话题：是否涉及知名IP/大厂/爆款/话题人物
2. 冲突看点：有没有裁员关厂、诉讼、抵制、翻车、竞争对垒、跳票争议
3. 行业信号：会不会影响行业格局/商业模式/岗位/资本/平台生态
4. 信息差：能不能讲清行业背后逻辑（成本/收购/版权/供应链/发行）
5. 受众关心：和玩家/观众的钱包、能玩到什么、追什么番、创作者机会有没有关系

筛掉低于 35 分的。对过线的，输出 JSON（保存为 out/scored.json）：
{
  "date": "YYYY-MM-DD",
  "topics": [
    {
      "title": "视频化中文标题（英文源要翻译，不要照搬新闻标题）",
      "domain": "游戏或动画",
      "region": "国内或海外",
      "source": "来源",
      "scores": {"热度":9,"冲突":8,"行业信号":9,"信息差":8,"受众":8},
      "why": "事实 + 冲突 + 对玩家/观众/行业的影响",
      "angles": "1) ...; 2) ...; 3) ...（3-5个可直接发展成脚本段落的角度）"
    }
  ]
}

另外：国产动画没有 RSS，请额外联网搜索「国产动画 新番定档 / 国漫 备案 / 腾讯B站国创 / 国产动画电影 票房」，把国漫热点并入打分。
```
</details>

打分标准 / 筛选阈值可在 [docs/scoring.md](./docs/scoring.md) 里自定义。

---

## 📋 命令一览

| 命令 | 作用 |
|---|---|
| `python -m acgdaily setup-base` | 一键创建飞书表并配置字段（首次用） |
| `python -m acgdaily fetch` | 抓取 RSS，产出 `out/acg_*.md` 原料清单 |
| `python -m acgdaily build` | 从 `out/scored.json` 生成选题卡 + `batch.json` |
| `python -m acgdaily push` | 把 `batch.json` 写入飞书（自动按标题去重） |
| `python -m acgdaily run` | 一站式（若已有 scored.json 则自动 build+push） |

**常用参数：**

```bash
python -m acgdaily fetch --domain anime      # 只抓动画
python -m acgdaily fetch --region cn         # 只抓国内
python -m acgdaily fetch --days 5            # 抓最近 5 天
python -m acgdaily push --no-dedup           # 关闭去重（强制全写）
```

---

## ⚙️ 配置详解

`config/config.json`：

| 键 | 说明 |
|---|---|
| `feishu.base_token` / `table_id` / `table_url` | 飞书表信息，`setup-base` 会自动回填 |
| `digest.days` | 抓取最近几天（默认 3） |
| `digest.max_items` | 进入打分池的最大条数（默认 150） |
| `digest.anime_min` | 动画候选保底数，防止被游戏挤掉（默认 40） |
| `digest.min_score` | 过线阈值（默认 35） |
| `digest.top_n` | 建议精选条数（默认 8） |
| `digest.enable_cn_anime_search` | 是否提示做国产动画搜索兜底 |
| `field_names.*` | 飞书表字段名，可改成你喜欢的叫法 |

---

## 🔧 自定义 RSS 源

编辑 `config/sources.json`，每个源一项：

```json
{ "name": "机核", "url": "https://www.gcores.com/rss", "domain": "game", "region": "cn" }
```

- `domain`: `game` | `anime`
- `region`: `cn` | `global`
- `anime_only`: 可选，`true` 表示这是综合流媒体源（如 Netflix），只保留动画相关条目

> 想加科技、影视等别的领域？直接加源 + 改打分维度即可，本质是同一套流水线。已验证可用的源见 [docs/sources.md](./docs/sources.md)。

---

## ⏰ 每天自动运行

- **Windows 任务计划程序 / Linux cron / GitHub Actions** 均可。
- 仓库自带一个 GitHub Actions 示例：[`.github/workflows/daily.yml`](./.github/workflows/daily.yml)（需自行配置 secrets）。
- 详见 [docs/automation.md](./docs/automation.md)。

---

## 📁 项目结构

```
acg-daily-digest/
├── acgdaily/              # 核心 Python 包（纯标准库）
│   ├── __main__.py        #   CLI 入口
│   ├── config.py          #   配置加载
│   ├── fetch.py           #   RSS 抓取聚合
│   ├── cards.py           #   选题卡 / CSV / batch.json 生成
│   ├── feishu.py          #   飞书 lark-cli 封装
│   └── setup_base.py      #   一键建表
├── config/
│   ├── sources.json       #   RSS 源清单（可自定义）
│   └── config.example.json#   配置模板（复制成 config.json）
├── docs/                  # 详细文档
├── out/                   # 运行产物（git 忽略）
└── README.md
```

---

## ❓ FAQ

**Q：为什么国产动画覆盖不如日漫全？**
国内二次元资讯主要在 B站 / 微博 / 公众号 / App 里，属于「围墙花园」，没有公开 RSS。本项目用**联网搜索兜底**补齐当日国漫热点（定档 / 备案 / 票房），能覆盖但不如 RSS 实时全量。这是平台数据不开放的客观限制。

**Q：抓取会不会被封 / 违法？**
只订阅网站**主动公开**的 RSS，不模拟登录、不破解、不高频请求，属于正常订阅行为。请遵守各源的服务条款。

**Q：一定要用飞书吗？**
写入用飞书，但 `build` 会同时产出 **CSV**，你完全可以只用 CSV 导入 Notion / Excel / 其他工具。

**Q：能换成别的打分维度吗？**
能。改 `acgdaily/cards.py` 里的 `DIMS`，并同步调整打分提示词即可。

**Q：不想用 AI 打分，能纯人工吗？**
能。`scored.json` 是纯文本，手动按格式填也行。

---

## 🤝 贡献

欢迎 PR 新的 RSS 源、打分维度、其他平台适配。见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 📜 License

[MIT](./LICENSE)
