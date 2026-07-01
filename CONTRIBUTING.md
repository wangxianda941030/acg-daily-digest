# 贡献指南

欢迎参与！以下几类贡献最受欢迎：

## 1. 补充 RSS 源

编辑 `config/sources.json` 新增一项，并在 `docs/sources.md` 登记状态。提交前请确认该源**能正常抓取**（可临时跑 `python -m acgdaily fetch` 验证日志里是 `[OK]`）。

特别欢迎：**可用的国内动画 / 二次元 RSS 源**（目前这块最缺）。

## 2. 新增打分维度 / 领域

- 改 `acgdaily/cards.py` 的 `DIMS`。
- 如果是全新领域（如影视、科技），可复制一份 sources 配置 + 调整维度。

## 3. 适配其他输出目标

目前支持飞书多维表格 + CSV。欢迎 PR：Notion、Airtable、本地 SQLite、Markdown 汇总邮件等。
建议按 `acgdaily/feishu.py` 的模式，新增独立模块，保持 `push` 可切换后端。

## 开发约定

- **纯标准库优先**：核心抓取 / 解析不引入第三方依赖，降低使用门槛。
- **不硬编码密钥 / token**：所有用户私有信息走 `config/config.json`（已 gitignore）。
- **UTF-8 无 BOM**：写入飞书的 `batch.json` 必须无 BOM。
- 提交前跑一遍 `python -m acgdaily fetch` 和 `build` 确保不报错。

## 提交流程

1. Fork & 新建分支
2. 改动 + 本地验证
3. PR 描述清楚动机与验证方式

感谢 🙏
