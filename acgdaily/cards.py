"""打分结果 -> 选题卡 / CSV / 飞书 batch.json。"""
import csv
import datetime as dt
import json
import os

# 5 个打分维度
DIMS = ["热度", "冲突", "行业信号", "信息差", "受众"]


def total(scores):
    return sum(int(scores.get(d, 0)) for d in DIMS)


def tier(t):
    if t >= 45:
        return "优先做"
    if t >= 40:
        return "候选"
    if t >= 35:
        return "备选"
    return "筛掉"


def build(scored, outdir, field_names, min_score=35):
    """scored: {date, topics:[...]}；field_names: config 里的字段映射。
    产出 topics_*.md / topics_*.csv / batch.json，返回 (passed, paths)。"""
    os.makedirs(outdir, exist_ok=True)
    date = scored.get("date") or dt.datetime.now(
        dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d")
    topics = scored.get("topics", [])
    for t in topics:
        t["_total"] = total(t.get("scores", {}))
    topics.sort(key=lambda x: x["_total"], reverse=True)
    passed = [t for t in topics if t["_total"] >= min_score]

    fn = field_names
    fields = [fn["title"], fn["domain"], fn["region"], fn["source"],
              fn["score"], fn["why"], fn["angles"], fn["passed"], fn["date"]]

    def row(t):
        return [t.get("title", ""), t.get("domain", ""), t.get("region", ""),
                t.get("source", ""), t["_total"], t.get("why", ""),
                t.get("angles", ""), "是", t.get("date") or f"{date} 00:00:00"]

    # Markdown
    md = [f"# 动漫游戏资讯库 · {date}\n",
          f"原料 {len(topics)} 条，过线(>={min_score}) {len(passed)} 条。\n",
          "## 打分明细\n",
          "| # | 选题 | 领域 | 地区 | 热度 | 冲突 | 行业 | 信息差 | 受众 | 总分 | 分级 |",
          "|---|---|---|---|--:|--:|--:|--:|--:|--:|---|"]
    for i, t in enumerate(passed, 1):
        s = t.get("scores", {})
        md.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            i, t.get("title", ""), t.get("domain", ""), t.get("region", ""),
            s.get("热度", 0), s.get("冲突", 0), s.get("行业信号", 0),
            s.get("信息差", 0), s.get("受众", 0), t["_total"], tier(t["_total"])))
    md.append("\n## 选题卡\n")
    for i, t in enumerate(passed, 1):
        md.append(f"### [{i}] {t.get('title','')}  ({t['_total']}分·{tier(t['_total'])})")
        md.append(f"- **领域/地区**: {t.get('domain','')} / {t.get('region','')}")
        md.append(f"- **来源**: {t.get('source','')}")
        md.append(f"- **为什么值得做**: {t.get('why','')}")
        md.append(f"- **切入角度**: {t.get('angles','')}")
        md.append("")
    md_path = os.path.join(outdir, f"topics_{date}.md")
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md))

    # CSV
    csv_path = os.path.join(outdir, f"topics_{date}.csv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields)
        for t in passed:
            w.writerow(row(t))

    # 飞书 batch.json (UTF-8 无 BOM)
    batch_path = os.path.join(outdir, "batch.json")
    with open(batch_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"fields": fields, "rows": [row(t) for t in passed]},
                  f, ensure_ascii=False, indent=2)

    return passed, {"md": md_path, "csv": csv_path, "batch": batch_path}
