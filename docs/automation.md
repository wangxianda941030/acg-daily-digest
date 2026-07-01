# 每天自动运行

打分环节需要 AI 判断，所以「全自动」有两种模式：

## 模式 A：AI Agent 驱动（推荐给用 AI 助手的人）

如果你在用支持定时任务的 AI 助手（本项目最初就是这么诞生的），直接让它每天定时执行：

> 「用 acg-daily-digest 跑今天的动漫游戏日报：fetch → 你按 5 维打分（含国产动画搜索兜底）→ build → push，写入我的飞书表。」

AI 会完成打分这一步。这是覆盖最全（含国产动画搜索）的方式。

## 模式 B：脚本定时 + 外部打分

抓取和写入可脚本化，打分调用你选的 LLM API。

### Windows 任务计划程序

创建每天 09:00 运行的任务，动作为：

```
python -m acgdaily fetch
# （你的打分脚本，产出 out/scored.json）
python -m acgdaily build
python -m acgdaily push
```

### Linux / macOS cron

```cron
0 9 * * * cd /path/to/acg-daily-digest && python -m acgdaily run >> out/cron.log 2>&1
```

> `run` 会先 fetch，若检测到 `out/scored.json` 就继续 build+push。你需要在 fetch 和 build 之间插入自己的打分步骤。

## GitHub Actions 示例

见 [`.github/workflows/daily.yml`](../.github/workflows/daily.yml)。注意：

- 需要把飞书凭证以 secrets 注入（或改用飞书应用 token 方式）。
- 打分步骤需接入你自己的 LLM API key（同样走 secrets）。
- 默认注释掉了实际执行，避免直接 fork 就误跑。

## 关于飞书授权过期

lark-cli 的授权 token 有有效期。若某天写入报鉴权错误，重新执行一次 `lark-cli auth login --recommend` 授权即可。
